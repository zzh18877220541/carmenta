# miletalk/utils/pipeline_controller.py
"""
Pipeline 交互式控制器 - Bad Case 重放的用户界面

提供键盘控制：
    - p: 暂停（当前 turn 完成后生效）
    暂停后进入交互模式，支持命令：
    - resume / r:   继续执行
    - rewind S T:    回溯到 session S, turn T
    - status:        显示当前进度和可用快照
    - quit / q:      保存并退出

关键设计：所有 stdin 读取都在同一个后台线程中进行，
避免多线程竞争 stdin 导致字符丢失。
"""
import logging
import sys
import threading
from queue import Queue, Empty
from typing import Optional, Tuple, Any

logger = logging.getLogger(__name__)


class RewindRequest(Exception):
    """由 controller 抛出，被 pipeline 主循环捕获"""

    def __init__(self, session_id: int, turn_id: int):
        self.session_id = session_id
        self.turn_id = turn_id
        super().__init__(f"RewindRequest -> session={session_id}, turn={turn_id}")


class KeyboardController:
    """
    键盘交互式 pipeline 控制器

    所有 stdin 读取都在单一后台线程中完成（避免竞争）：
    - 运行态：cbreak 模式，按 p 暂停
    - 暂停态：恢复正常终端，行输入模式处理命令
    主线程仅通过 Event + Queue 与监听线程通信。
    """

    def __init__(self):
        self._pause_event = threading.Event()
        self._pause_event.set()  # 初始为运行态
        self._command_queue: Queue = Queue()
        self._listener_thread: Optional[threading.Thread] = None
        self._running = False
        self._is_tty = sys.stdin.isatty()
        self._current_session_id: int = 0
        self._current_turn_id: int = 0
        self._snapshot_labels: list = []
        self._old_settings = None

    @property
    def is_paused(self) -> bool:
        return not self._pause_event.is_set()

    def start(self):
        """启动键盘监听。非 TTY 环境下静默跳过。"""
        if not self._is_tty:
            logger.info("[Controller] 非 TTY 环境，键盘控制已禁用")
            return
        self._running = True
        self._listener_thread = threading.Thread(
            target=self._listener_loop, daemon=True, name="kbd-controller"
        )
        self._listener_thread.start()
        print("⌨️  [Controller] 键盘控制已启用 (p=暂停)")

    def stop(self):
        """停止键盘监听"""
        self._running = False
        self._restore_terminal()

    def update_position(self, session_id: int, turn_id: int):
        """pipeline 在每个 turn 开始时调用，更新当前位置"""
        self._current_session_id = session_id
        self._current_turn_id = turn_id

    def update_snapshot_labels(self, labels: list):
        """更新可用的快照标签列表"""
        self._snapshot_labels = labels

    def check_at_turn_boundary(self) -> Optional[Tuple[str, Any]]:
        """
        在每个 turn 结束后调用。

        暂停时阻塞直到监听线程处理完用户命令并恢复。
        返回 None 表示正常继续，否则返回 (command, payload)。
        """
        self._pause_event.wait()

        try:
            return self._command_queue.get_nowait()
        except Empty:
            return None

    # ========== 后台线程：统一处理所有 stdin 读取 ==========

    def _listener_loop(self):
        """
        后台线程主循环，在 cbreak 模式和行输入模式之间切换。
        所有 stdin 读取都在此线程内完成。
        """
        try:
            while self._running:
                if self._pause_event.is_set():
                    self._wait_for_pause_key()
                else:
                    self._run_interactive_prompt()
        except Exception as e:
            logger.debug(f"[Controller] 监听线程退出: {e}")
        finally:
            self._restore_terminal()

    def _wait_for_pause_key(self):
        """cbreak 模式：等待用户按 p"""
        try:
            import tty
            import termios

            fd = sys.stdin.fileno()
            self._old_settings = termios.tcgetattr(fd)
            tty.setcbreak(fd)

            while self._running and self._pause_event.is_set():
                ch = sys.stdin.read(1)
                if not ch:
                    self._running = False
                    break
                if ch == "p":
                    self._pause_event.clear()
                    sys.stdout.write(
                        f"\n⏸️  [暂停] 当前位置: Session {self._current_session_id}, "
                        f"Turn {self._current_turn_id}\n"
                    )
                    sys.stdout.flush()
                    break
        except (ImportError, OSError) as e:
            logger.debug(f"[Controller] cbreak 不可用: {e}")
            self._running = False
        finally:
            self._restore_terminal()

    def _run_interactive_prompt(self):
        """行输入模式：处理暂停后的用户命令（在监听线程中运行）"""
        self._print_interactive_help()

        while self._running and not self._pause_event.is_set():
            try:
                line = input("replay> ").strip()
            except (EOFError, KeyboardInterrupt):
                self._pause_event.set()
                self._command_queue.put(("quit", None))
                return

            if not line:
                continue

            parts = line.split()
            cmd = parts[0].lower()

            if cmd in ("r", "resume"):
                print("▶️  [恢复] 继续执行")
                self._pause_event.set()
                return

            elif cmd == "rewind":
                if len(parts) < 3:
                    print("用法: rewind <session_id> <turn_id>")
                    continue
                try:
                    s, t = int(parts[1]), int(parts[2])
                except ValueError:
                    print("session_id 和 turn_id 必须是整数")
                    continue
                print(f"⏪ [回溯] -> Session {s}, Turn {t}")
                self._command_queue.put(("rewind", (s, t)))
                self._pause_event.set()
                return

            elif cmd == "status":
                self._print_status()

            elif cmd in ("q", "quit"):
                print("💾 [退出] 保存并退出...")
                self._command_queue.put(("quit", None))
                self._pause_event.set()
                return

            else:
                print(f"未知命令: {cmd}")
                self._print_interactive_help()

    # ========== 终端管理 ==========

    def _restore_terminal(self):
        if self._old_settings is not None:
            try:
                import termios
                termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, self._old_settings)
                self._old_settings = None
            except Exception:
                pass

    # ========== 输出 ==========

    def _print_interactive_help(self):
        print("─" * 40)
        print("  可用命令:")
        print("    r / resume       继续执行")
        print("    rewind S T       回溯到 Session S, Turn T")
        print("    status           显示当前进度和可用快照")
        print("    q / quit         保存并退出")
        print("─" * 40)

    def _print_status(self):
        print(f"  当前位置: Session {self._current_session_id}, Turn {self._current_turn_id}")
        if self._snapshot_labels:
            print(f"  可用快照 ({len(self._snapshot_labels)}):")
            for label in self._snapshot_labels[-10:]:
                print(f"    - {label}")
            if len(self._snapshot_labels) > 10:
                print(f"    ... 共 {len(self._snapshot_labels)} 个")
        else:
            print("  暂无记忆快照")
