"""
HTML Report Generator - 对话 HTML 报告生成器

将 conversation.json 数据转换为人类友好的 HTML 页面，
支持浏览器直接打开查看。

特性：
- 单文件 HTML，不依赖任何外部资源
- 清晰的会话/轮次视觉分隔
- 工具调用可折叠展开
- Stage 描述、标记以徽章形式展示
- 支持明/暗主题
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union


def generate_html_report(
    conversation_data: Dict[str, Any],
    title: str = "Conversation Report",
    generated_at: Optional[str] = None,
    reviews_data: Optional[Dict[str, Any]] = None,
) -> str:
    """将对话数据转换为 HTML 报告

    Args:
        conversation_data: conversation.json 的数据（dict 格式）
        title: 报告标题
        generated_at: 生成时间字符串
        reviews_data: reviews.json 的数据（dict 格式，可选）

    Returns:
        完整的 HTML 字符串
    """
    if generated_at is None:
        generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    sessions = conversation_data.get("sessions", [])
    conversation_id = conversation_data.get("id", "N/A")

    # 构建 session_id -> review 的映射
    reviews_by_session: Dict[int, Dict[str, Any]] = {}
    if reviews_data:
        for rs in reviews_data.get("sessions", []):
            sid = rs.get("session_id")
            if sid is not None:
                reviews_by_session[sid] = rs

    # 统计信息
    total_sessions = len(sessions)
    total_turns = sum(len(s.get("turns", [])) for s in sessions)
    total_tool_calls = sum(
        len(t.get("tool_calls", []))
        for s in sessions
        for t in s.get("turns", [])
    )

    # 评审统计
    overall_stats = reviews_data.get("overall_statistics", {}) if reviews_data else {}
    review_stats_html = ""
    if reviews_data:
        tool_stats = overall_stats.get("tool_statistics", {})
        tool_acc = tool_stats.get("accuracy_rate", "N/A")
        mem_rates = overall_stats.get("memory_success_rates", {})
        mem_items = []
        for mem_type, stats in mem_rates.items():
            if stats.get("total", 0) > 0:
                mem_items.append(f"{mem_type}: {stats.get('rate', 'N/A')}")
        mem_display = ", ".join(mem_items) if mem_items else "N/A"
        review_stats_html = f"""
        <div class="stat-item">
            <span class="stat-value">{tool_acc}</span>
            <span class="stat-label">工具准确率</span>
        </div>
        <div class="stat-item">
            <span class="stat-value">{mem_display}</span>
            <span class="stat-label">记忆成功率</span>
        </div>"""

    sessions_html = "\n".join(
        _render_session(session, idx + 1, total_sessions,
                        reviews_by_session.get(session.get("id")))
        for idx, session in enumerate(sessions)
    )

    return _HTML_TEMPLATE.format(
        title=_escape(title),
        generated_at=_escape(generated_at),
        conversation_id=conversation_id,
        total_sessions=total_sessions,
        total_turns=total_turns,
        total_tool_calls=total_tool_calls,
        review_stats_html=review_stats_html,
        sessions_html=sessions_html,
    )


def save_html_report(
    conversation_data: Dict[str, Any],
    output_path: Union[str, Path],
    reviews_data: Optional[Dict[str, Any]] = None,
    **kwargs,
) -> Path:
    """生成并保存 HTML 报告

    Args:
        conversation_data: conversation.json 的数据
        output_path: 输出文件路径
        reviews_data: reviews.json 的数据（可选）
        **kwargs: 传递给 generate_html_report 的额外参数

    Returns:
        保存的文件路径
    """
    output_path = Path(output_path)
    html = generate_html_report(conversation_data, reviews_data=reviews_data, **kwargs)
    output_path.write_text(html, encoding="utf-8")
    return output_path


# ─── 内部渲染函数 ─────────────────────────────────────────


def _escape(text: str) -> str:
    """HTML 转义"""
    if not text:
        return ""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#39;")
    )


def _render_session(session: Dict, session_num: int, total: int,
                    review: Optional[Dict] = None) -> str:
    """渲染单个会话"""
    session_id = session.get("id", session_num)
    started_at = session.get("started_at", "")
    turns = session.get("turns", [])
    terminated_early = session.get("terminated_early", False)
    termination_reason = session.get("termination_reason")

    # 从第一个 turn 获取 scenario 信息（stage_description）
    scenario_hint = ""
    if turns:
        first_stage = turns[0].get("stage_description", "")
        if first_stage:
            scenario_hint = first_stage

    # 渲染 turns（按 user-assistant 配对）
    turns_html = _render_turns(turns)

    # 终止标记
    termination_html = ""
    if terminated_early:
        reason_text = _escape(termination_reason or "未知原因")
        termination_html = f"""
        <div class="termination-notice">
            <span class="badge badge-error">提前终止</span>
            <span>{reason_text}</span>
        </div>"""

    # 审核结果
    review_html = _render_review(review) if review else ""

    # session header 中的评审徽章
    review_badge = ""
    if review:
        summary = review.get("session_summary", {})
        ts = summary.get("tool_statistics", {})
        acc_score = summary.get("answer_accuracy_score", "")
        if ts:
            err = ts.get("error_calls", 0) + ts.get("missed_calls", 0)
            tool_total = ts.get("total_tool_scenes", 0)
            if tool_total > 0 and err == 0:
                score_class = "badge-score-high"
                review_badge = f'<span class="badge {score_class}">&#x2705; 工具全对</span>'
            elif tool_total > 0:
                score_class = "badge-score-low" if err > 1 else "badge-score-mid"
                review_badge = f'<span class="badge {score_class}">&#x26a0; 工具错误 {err}/{tool_total}</span>'
        if acc_score and acc_score != "not_applicable":
            acc_map = {"correct": "&#x2705;", "partially_correct": "&#x1f7e1;", "incorrect": "&#x274c;"}
            review_badge += f' <span class="badge badge-info">{acc_map.get(acc_score, "")} 记忆{acc_score}</span>'
        if not review_badge and summary.get("overall_assessment", "").startswith("本 session 无需"):
            review_badge = '<span class="badge badge-info">&#x23ed; 跳过审核</span>'

    # scenario 名称
    scenario_name = review.get("scenario", "") if review else ""
    scenario_badge = f'<span class="badge badge-scenario">{_escape(scenario_name)}</span>' if scenario_name else ""

    return f"""
    <div class="session" id="session-{session_id}">
        <div class="session-header" onclick="toggleSession(this)">
            <div class="session-title">
                <span class="session-icon">&#x1f4cb;</span>
                <span>会话 {session_num}/{total}</span>
                {scenario_badge}
                <span class="session-meta">ID: {session_id} | {_escape(started_at)}</span>
            </div>
            <div class="session-stats">
                {review_badge}
                <span class="badge badge-info">{len(turns)} turns</span>
                <span class="expand-icon">&#x25BC;</span>
            </div>
        </div>
        <div class="session-body">
            {turns_html}
            {termination_html}
            {review_html}
        </div>
    </div>"""


def _render_turns(turns: List[Dict]) -> str:
    """渲染对话轮次列表"""
    parts = []
    i = 0
    while i < len(turns):
        turn = turns[i]
        parts.append(_render_turn(turn))
        i += 1
    return "\n".join(parts)


def _render_turn(turn: Dict) -> str:
    """渲染单个 turn"""
    speaker = turn.get("speaker", "unknown")
    turn_id = turn.get("id", "?")
    text = turn.get("text", "") or ""
    stage_desc = turn.get("stage_description", "")
    tool_calls = turn.get("tool_calls", [])
    tool_call_legacy = turn.get("tool_call")
    env_desc = turn.get("environment_description", "")

    is_user = speaker == "user"
    speaker_label = "&#x1f464; 用户" if is_user else "&#x1f916; 助手"
    turn_class = "turn-user" if is_user else "turn-assistant"

    # 标记徽章
    badges_html = _render_badges(turn)

    # Stage 描述
    stage_html = ""
    if stage_desc:
        stage_html = f'<div class="stage-desc">&#x1f3ac; {_escape(stage_desc)}</div>'

    # 对话文本
    text_html = _render_text(text, is_user)

    # 工具调用
    tool_calls_html = ""
    if tool_calls:
        tool_calls_html = _render_tool_calls(tool_calls, turn_id, speaker)

    # 旧格式的单个 tool_call
    legacy_tool_html = ""
    if tool_call_legacy and isinstance(tool_call_legacy, dict):
        legacy_tool_html = _render_legacy_tool_call(tool_call_legacy)

    # 环境描述
    env_html = ""
    if env_desc:
        env_html = f'<div class="env-desc">&#x1f30d; {_escape(env_desc)}</div>'

    return f"""
            <div class="turn {turn_class}">
                <div class="turn-header">
                    <span class="speaker">{speaker_label}</span>
                    <span class="turn-id">Turn {turn_id}</span>
                    {badges_html}
                </div>
                {stage_html}
                {text_html}
                {legacy_tool_html}
                {tool_calls_html}
                {env_html}
            </div>"""


def _render_badges(turn: Dict) -> str:
    """渲染标记徽章"""
    badges = []
    if turn.get("query"):
        badges.append('<span class="badge badge-query">&#x1f50d; 查询</span>')
    if turn.get("answer"):
        badges.append('<span class="badge badge-answer">&#x1f4ac; 回答</span>')
    if turn.get("end"):
        badges.append('<span class="badge badge-end">&#x2714; 结束</span>')
    if turn.get("error"):
        badges.append('<span class="badge badge-error">&#x274c; 错误</span>')
    return " ".join(badges)


def _render_text(text: str, is_user: bool) -> str:
    """渲染对话文本，尝试解析 JSON 格式的思考过程"""
    if not text:
        return '<div class="turn-text empty-text">(无文本)</div>'

    # 尝试解析为 JSON（结构化输出）
    try:
        data = json.loads(text)
        if isinstance(data, dict) and ("text" in data or "stage" in data):
            return _render_structured_text(data)
    except (json.JSONDecodeError, TypeError):
        pass

    # 普通文本
    escaped = _escape(text)
    # 将换行转为 <br>
    escaped = escaped.replace("\n", "<br>")
    return f'<div class="turn-text">{escaped}</div>'


def _render_structured_text(data: Dict) -> str:
    """渲染结构化 JSON 文本（含思考过程）"""
    parts = []

    # 思考过程
    thinking_items = []
    if "stage" in data:
        thinking_items.append(f"<strong>当前阶段:</strong> {_escape(str(data['stage']))}")
    if "last_stage" in data:
        thinking_items.append(f"<strong>上一阶段:</strong> {_escape(str(data['last_stage']))}")
    if "stage_reason" in data:
        thinking_items.append(f"<strong>阶段判断:</strong> {_escape(str(data['stage_reason']))}")
    if "query_reason" in data:
        thinking_items.append(f"<strong>Query 判断:</strong> {_escape(str(data['query_reason']))}")
    if "end_reason" in data:
        thinking_items.append(f"<strong>End 判断:</strong> {_escape(str(data['end_reason']))}")
    if "text_reason" in data:
        thinking_items.append(f"<strong>文本理由:</strong> {_escape(str(data['text_reason']))}")

    if thinking_items:
        items_html = "".join(f"<li>{item}</li>" for item in thinking_items)
        parts.append(f"""
        <details class="thinking-block">
            <summary>&#x1f4ad; 思考过程</summary>
            <ul>{items_html}</ul>
        </details>""")

    # 实际说话内容
    actual_text = data.get("text", "")
    if actual_text:
        escaped = _escape(actual_text).replace("\n", "<br>")
        parts.append(f'<div class="turn-text">{escaped}</div>')

    return "\n".join(parts)


def _render_tool_calls(tool_calls: List[Dict], turn_id, speaker: str) -> str:
    """渲染工具调用列表（可折叠）"""
    if not tool_calls:
        return ""

    items = []
    for idx, tc in enumerate(tool_calls):
        name = tc.get("name", "unknown")
        args = tc.get("args", {})
        result = tc.get("result", "")

        args_json = json.dumps(args, ensure_ascii=False, indent=2) if args else "{}"
        result_str = str(result) if result else ""

        # 结果预览（截取前 200 字符）
        result_preview = result_str[:200]
        if len(result_str) > 200:
            result_preview += "..."

        items.append(f"""
            <div class="tool-call-item">
                <div class="tool-name">&#x1f527; {_escape(name)}</div>
                <details class="tool-details">
                    <summary>参数</summary>
                    <pre class="tool-json">{_escape(args_json)}</pre>
                </details>
                <details class="tool-details">
                    <summary>结果 ({len(result_str)} 字符)</summary>
                    <pre class="tool-json">{_escape(result_str)}</pre>
                </details>
            </div>""")

    items_html = "\n".join(items)
    return f"""
        <details class="tool-calls-block" open>
            <summary>&#x1f6e0; 工具调用 ({len(tool_calls)})</summary>
            {items_html}
        </details>"""


def _render_legacy_tool_call(tool_call: Dict) -> str:
    """渲染旧格式的单个 tool_call"""
    name = tool_call.get("name", "unknown")
    args = tool_call.get("arguments", {})
    desc = tool_call.get("description", "")

    args_json = json.dumps(args, ensure_ascii=False, indent=2) if args else "{}"

    desc_html = ""
    if desc:
        desc_html = f'<div class="tool-desc">{_escape(desc)}</div>'

    return f"""
        <div class="legacy-tool-call">
            <span class="tool-name">&#x1f527; {_escape(name)}</span>
            {desc_html}
            <details class="tool-details">
                <summary>参数</summary>
                <pre class="tool-json">{_escape(args_json)}</pre>
            </details>
        </div>"""


# ─── 审核结果渲染 ──────────────────────────────────────────


def _render_review(review: Dict) -> str:
    """渲染单个 session 的审核结果"""
    reviews = review.get("reviews", [])
    summary = review.get("session_summary", {})

    if not reviews and not summary:
        return ""

    # 无需审核的 session
    assessment = summary.get("overall_assessment", "")
    if not reviews and "无需审核" in assessment:
        return f"""
        <div class="review-section review-skipped">
            <div class="review-section-header">
                <span>&#x1f4ca; 评审结果</span>
                <span class="badge badge-info">跳过</span>
            </div>
            <div class="review-summary-text">{_escape(assessment)}</div>
        </div>"""

    # 渲染每条评审
    review_items = []
    for r in reviews:
        review_items.append(_render_single_review(r))
    reviews_html = "\n".join(review_items)

    # 渲染 session 总结
    summary_html = _render_review_summary(summary) if summary else ""

    return f"""
        <div class="review-section">
            <div class="review-section-header" onclick="this.parentElement.classList.toggle('collapsed')">
                <span>&#x1f4ca; 评审结果 ({len(reviews)} 条)</span>
                <span class="expand-icon">&#x25BC;</span>
            </div>
            <div class="review-section-body">
                {reviews_html}
                {summary_html}
            </div>
        </div>"""


def _render_single_review(r: Dict) -> str:
    """渲染单条评审"""
    turn_id = r.get("turn_id", "?")
    user_q = _escape(r.get("user_question", ""))
    assistant_a = _escape(r.get("assistant_answer", ""))

    # 工具 classification 徽章
    tool_usage = r.get("tool_usage", {})
    classification = tool_usage.get("classification", "not_applicable")
    cls_map = {
        "correct_call": ("score-high", "&#x2705; 工具正确"),
        "error_call": ("score-low", "&#x274c; 工具错误"),
        "missed_call": ("score-low", "&#x26a0; 假装执行"),
        "tool_unavailable": ("score-mid", "&#x1f6ab; 工具不可用"),
        "not_applicable": ("score-na", ""),
    }
    score_class, cls_label = cls_map.get(classification, ("score-na", ""))

    # 各维度
    dims = []

    # 工具使用
    if tool_usage:
        tu_icon = "&#x2705;" if tool_usage.get("score") else "&#x274c;"
        tu_calls = tool_usage.get("tool_calls", [])
        tu_issues = tool_usage.get("issues", [])
        calls_text = f" ({', '.join(tu_calls)})" if tu_calls else ""
        cls_badge = f' <span class="badge badge-info">{_escape(classification)}</span>' if classification != "not_applicable" else ""
        issues_html = "".join(f'<div class="review-issue">&#x26a0; {_escape(i)}</div>' for i in tu_issues)
        dims.append(f"""
            <div class="review-dim">
                <span class="review-dim-label">{tu_icon} 工具使用{_escape(calls_text)}{cls_badge}</span>
                {issues_html}
            </div>""")

    # 记忆使用
    mem_usage = r.get("memory_usage", {})
    if mem_usage:
        mu_icon = "&#x2705;" if mem_usage.get("score") else "&#x274c;"
        mu_reasoning = mem_usage.get("reasoning", "")
        mu_issues = mem_usage.get("issues", [])
        reasoning_html = f'<div class="review-reasoning">{_escape(mu_reasoning)}</div>' if mu_reasoning else ""
        issues_html = "".join(f'<div class="review-issue">&#x26a0; {_escape(i)}</div>' for i in mu_issues)
        dims.append(f"""
            <div class="review-dim">
                <span class="review-dim-label">{mu_icon} 记忆使用</span>
                {reasoning_html}
                {issues_html}
            </div>""")

    # 回复质量
    resp_quality = r.get("response_quality", {})
    if resp_quality:
        rq_icon = "&#x2705;" if resp_quality.get("score") else "&#x274c;"
        rq_issues = resp_quality.get("issues", [])
        issues_html = "".join(f'<div class="review-issue">&#x26a0; {_escape(i)}</div>' for i in rq_issues)
        dims.append(f"""
            <div class="review-dim">
                <span class="review-dim-label">{rq_icon} 回复质量</span>
                {issues_html}
            </div>""")

    # 答案准确性
    answer_acc = r.get("answer_accuracy", {})
    if answer_acc:
        acc_score = answer_acc.get("score", "")
        acc_label_map = {
            "correct": ("&#x2705;", "正确"),
            "partially_correct": ("&#x1f7e1;", "部分正确"),
            "incorrect": ("&#x274c;", "错误"),
            "not_applicable": ("&#x2796;", "不适用"),
        }
        acc_icon, acc_label = acc_label_map.get(acc_score, ("&#x2753;", str(acc_score)))
        acc_reasoning = answer_acc.get("reasoning", "")
        acc_issues = answer_acc.get("issues", [])
        reasoning_html = f'<div class="review-reasoning">{_escape(acc_reasoning)}</div>' if acc_reasoning else ""
        issues_html = "".join(f'<div class="review-issue">&#x26a0; {_escape(i)}</div>' for i in acc_issues)
        dims.append(f"""
            <div class="review-dim">
                <span class="review-dim-label">{acc_icon} 答案准确性: {acc_label}</span>
                {reasoning_html}
                {issues_html}
            </div>""")

    dims_html = "\n".join(dims)

    # 建议
    suggestions = r.get("suggestions", [])
    suggestions_html = ""
    if suggestions:
        sug_items = "".join(f"<li>{_escape(s)}</li>" for s in suggestions)
        suggestions_html = f'<div class="review-suggestions"><strong>&#x1f4a1; 建议：</strong><ul>{sug_items}</ul></div>'

    # answer_flag 标记
    answer_flag = r.get("answer_flag")
    flag_badge = '<span class="badge badge-answer">&#x1f4ac; 回答</span>' if answer_flag else ""

    return f"""
            <div class="review-item">
                <div class="review-item-header">
                    <span class="review-turn-id">Turn {turn_id}</span>
                    {flag_badge}
                    {"<span class='review-score " + score_class + "'>" + cls_label + "</span>" if cls_label else ""}
                </div>
                <div class="review-qa">
                    <div class="review-q"><strong>&#x1f464; 用户:</strong> {user_q}</div>
                    <div class="review-a"><strong>&#x1f916; 助手:</strong> {assistant_a}</div>
                </div>
                <div class="review-dims">
                    {dims_html}
                </div>
                {suggestions_html}
            </div>"""


def _render_review_summary(summary: Dict) -> str:
    """渲染 session 评审总结"""
    total = summary.get("total_turns_reviewed", 0)
    mem_errors = summary.get("memory_errors", 0)
    issues = summary.get("common_issues", [])
    assessment = summary.get("overall_assessment", "")
    acc_score = summary.get("answer_accuracy_score", "")

    acc_map = {
        "correct": "&#x2705; 正确",
        "partially_correct": "&#x1f7e1; 部分正确",
        "incorrect": "&#x274c; 错误",
    }
    acc_display = acc_map.get(acc_score, "")

    ts = summary.get("tool_statistics", {})
    tool_stats_html = ""
    if ts:
        correct = ts.get("correct_calls", 0)
        errors = ts.get("error_calls", 0)
        missed = ts.get("missed_calls", 0)
        unavail = ts.get("tool_unavailable", 0)
        tool_total = ts.get("total_tool_scenes", 0)
        tool_stats_html = (
            f"<span>工具: {correct}&#x2705; {errors}&#x274c; {missed}&#x26a0; "
            f"{unavail}&#x1f6ab; / {tool_total}总</span>"
        )

    issues_html = ""
    if issues:
        issues_items = "".join(f"<li>{_escape(i)}</li>" for i in issues)
        issues_html = f'<ul class="review-issues-list">{issues_items}</ul>'

    return f"""
            <div class="review-summary">
                <div class="review-summary-header">&#x1f4dd; 会话总结</div>
                <div class="review-summary-stats">
                    <span>审核轮次: {total}</span>
                    {tool_stats_html}
                    <span>记忆错误: {mem_errors}</span>
                    {"<span>准确性: " + acc_display + "</span>" if acc_display else ""}
                </div>
                {issues_html}
                <div class="review-summary-text">{_escape(assessment)}</div>
            </div>"""


# ─── HTML 模板 ────────────────────────────────────────────

_HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>
:root {{
    --bg: #f8f9fa;
    --bg-card: #ffffff;
    --text: #1a1a2e;
    --text-secondary: #6c757d;
    --border: #e9ecef;
    --user-bg: #e3f2fd;
    --user-border: #90caf9;
    --user-accent: #1565c0;
    --assistant-bg: #e8f5e9;
    --assistant-border: #a5d6a7;
    --assistant-accent: #2e7d32;
    --tool-bg: #fff8e1;
    --tool-border: #ffe082;
    --thinking-bg: #f3e5f5;
    --thinking-border: #ce93d8;
    --stage-bg: #e0f2f1;
    --stage-text: #00695c;
    --env-bg: #fce4ec;
    --env-text: #c62828;
    --shadow: 0 1px 3px rgba(0,0,0,0.08);
    --shadow-hover: 0 4px 12px rgba(0,0,0,0.12);
    --radius: 8px;
    --radius-sm: 4px;
}}

[data-theme="dark"] {{
    --bg: #1a1a2e;
    --bg-card: #16213e;
    --text: #e0e0e0;
    --text-secondary: #9e9e9e;
    --border: #2a2a4a;
    --user-bg: #1a237e20;
    --user-border: #5c6bc0;
    --user-accent: #82b1ff;
    --assistant-bg: #1b5e2020;
    --assistant-border: #66bb6a;
    --assistant-accent: #69f0ae;
    --tool-bg: #f57f1710;
    --tool-border: #ff9800;
    --thinking-bg: #4a148c20;
    --thinking-border: #ab47bc;
    --stage-bg: #00695c15;
    --stage-text: #80cbc4;
    --env-bg: #b7131320;
    --env-text: #ef9a9a;
    --shadow: 0 1px 3px rgba(0,0,0,0.3);
    --shadow-hover: 0 4px 12px rgba(0,0,0,0.4);
}}

* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans SC", sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.6;
    padding: 20px;
    max-width: 960px;
    margin: 0 auto;
}}

/* ── Header ── */
.report-header {{
    text-align: center;
    padding: 30px 20px;
    margin-bottom: 24px;
    background: var(--bg-card);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
}}
.report-header h1 {{
    font-size: 1.8em;
    margin-bottom: 12px;
    font-weight: 700;
}}
.report-meta {{
    color: var(--text-secondary);
    font-size: 0.9em;
    margin-top: 8px;
}}
.stats {{
    display: flex;
    justify-content: center;
    gap: 24px;
    margin-top: 16px;
    flex-wrap: wrap;
}}
.stat-item {{
    display: flex;
    flex-direction: column;
    align-items: center;
}}
.stat-value {{
    font-size: 1.5em;
    font-weight: 700;
    color: var(--user-accent);
}}
.stat-label {{
    font-size: 0.8em;
    color: var(--text-secondary);
}}

/* ── Theme Toggle ── */
.theme-toggle {{
    position: fixed;
    top: 16px;
    right: 16px;
    z-index: 100;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 6px 14px;
    cursor: pointer;
    font-size: 0.85em;
    box-shadow: var(--shadow);
    transition: all 0.2s;
}}
.theme-toggle:hover {{
    box-shadow: var(--shadow-hover);
}}

/* ── Session ── */
.session {{
    margin-bottom: 20px;
    background: var(--bg-card);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    overflow: hidden;
}}
.session-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 20px;
    background: linear-gradient(135deg, var(--user-accent), var(--assistant-accent));
    color: white;
    cursor: pointer;
    user-select: none;
    transition: opacity 0.2s;
}}
.session-header:hover {{ opacity: 0.92; }}
.session-title {{
    display: flex;
    align-items: center;
    gap: 8px;
    font-weight: 600;
}}
.session-icon {{ font-size: 1.2em; }}
.session-meta {{
    font-size: 0.8em;
    opacity: 0.85;
    margin-left: 8px;
}}
.session-stats {{
    display: flex;
    align-items: center;
    gap: 8px;
}}
.expand-icon {{
    transition: transform 0.3s;
    font-size: 0.8em;
}}
.session.collapsed .expand-icon {{
    transform: rotate(-90deg);
}}
.session.collapsed .session-body {{
    display: none;
}}
.session-body {{
    padding: 16px 20px;
}}

/* ── Turn ── */
.turn {{
    margin-bottom: 16px;
    padding: 14px 16px;
    border-radius: var(--radius);
    border-left: 4px solid transparent;
    transition: box-shadow 0.2s;
}}
.turn:hover {{ box-shadow: var(--shadow-hover); }}
.turn:last-child {{ margin-bottom: 0; }}
.turn-user {{
    background: var(--user-bg);
    border-left-color: var(--user-border);
}}
.turn-assistant {{
    background: var(--assistant-bg);
    border-left-color: var(--assistant-border);
}}
.turn-header {{
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
    flex-wrap: wrap;
}}
.speaker {{
    font-weight: 600;
    font-size: 0.9em;
}}
.turn-user .speaker {{ color: var(--user-accent); }}
.turn-assistant .speaker {{ color: var(--assistant-accent); }}
.turn-id {{
    font-size: 0.75em;
    color: var(--text-secondary);
    background: var(--border);
    padding: 1px 6px;
    border-radius: 10px;
}}
.turn-text {{
    font-size: 0.95em;
    line-height: 1.7;
    white-space: pre-wrap;
    word-break: break-word;
}}
.empty-text {{
    color: var(--text-secondary);
    font-style: italic;
}}

/* ── Badges ── */
.badge {{
    display: inline-block;
    padding: 1px 8px;
    border-radius: 10px;
    font-size: 0.72em;
    font-weight: 600;
    letter-spacing: 0.02em;
}}
.badge-info {{
    background: rgba(255,255,255,0.3);
    color: white;
}}
.badge-query {{
    background: #e3f2fd;
    color: #1565c0;
    border: 1px solid #90caf9;
}}
.badge-answer {{
    background: #e8f5e9;
    color: #2e7d32;
    border: 1px solid #a5d6a7;
}}
.badge-end {{
    background: #f3e5f5;
    color: #7b1fa2;
    border: 1px solid #ce93d8;
}}
.badge-error {{
    background: #ffebee;
    color: #c62828;
    border: 1px solid #ef9a9a;
}}

/* ── Stage Description ── */
.stage-desc {{
    font-size: 0.82em;
    color: var(--stage-text);
    background: var(--stage-bg);
    padding: 4px 10px;
    border-radius: var(--radius-sm);
    margin-bottom: 8px;
    display: inline-block;
}}

/* ── Environment Description ── */
.env-desc {{
    font-size: 0.82em;
    color: var(--env-text);
    background: var(--env-bg);
    padding: 4px 10px;
    border-radius: var(--radius-sm);
    margin-top: 8px;
    display: inline-block;
}}

/* ── Thinking Block ── */
.thinking-block {{
    background: var(--thinking-bg);
    border: 1px solid var(--thinking-border);
    border-radius: var(--radius-sm);
    padding: 6px 10px;
    margin-bottom: 8px;
    font-size: 0.85em;
}}
.thinking-block summary {{
    cursor: pointer;
    font-weight: 600;
    color: var(--thinking-border);
}}
.thinking-block ul {{
    list-style: none;
    padding: 6px 0 0 0;
}}
.thinking-block li {{
    padding: 2px 0;
    border-bottom: 1px solid var(--border);
}}
.thinking-block li:last-child {{ border-bottom: none; }}

/* ── Tool Calls ── */
.tool-calls-block {{
    background: var(--tool-bg);
    border: 1px solid var(--tool-border);
    border-radius: var(--radius-sm);
    padding: 8px 12px;
    margin-top: 10px;
    font-size: 0.85em;
}}
.tool-calls-block > summary {{
    cursor: pointer;
    font-weight: 600;
    color: #e65100;
}}
.tool-call-item {{
    padding: 8px 0;
    border-bottom: 1px dashed var(--tool-border);
}}
.tool-call-item:last-child {{ border-bottom: none; }}
.tool-name {{
    font-weight: 600;
    color: #e65100;
    margin-bottom: 4px;
}}
.tool-details {{
    margin-top: 4px;
    margin-left: 12px;
}}
.tool-details summary {{
    cursor: pointer;
    font-size: 0.9em;
    color: var(--text-secondary);
}}
.tool-json {{
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    padding: 8px;
    font-family: "SF Mono", "Fira Code", "Cascadia Code", Menlo, monospace;
    font-size: 0.85em;
    overflow-x: auto;
    white-space: pre-wrap;
    word-break: break-all;
    max-height: 300px;
    overflow-y: auto;
}}

/* ── Legacy tool call ── */
.legacy-tool-call {{
    background: var(--tool-bg);
    border: 1px solid var(--tool-border);
    border-radius: var(--radius-sm);
    padding: 8px 12px;
    margin-top: 8px;
    font-size: 0.85em;
}}
.tool-desc {{
    font-size: 0.85em;
    color: var(--text-secondary);
    margin: 2px 0 4px 0;
}}

/* ── Termination Notice ── */
.termination-notice {{
    margin-top: 12px;
    padding: 10px 14px;
    background: #ffebee;
    border: 1px solid #ef9a9a;
    border-radius: var(--radius-sm);
    font-size: 0.9em;
}}

/* ── Review Section ── */
.review-section {{
    margin-top: 20px;
    border: 2px solid #7c4dff;
    border-radius: var(--radius);
    overflow: hidden;
}}
.review-section.collapsed .review-section-body {{ display: none; }}
.review-section.collapsed .expand-icon {{ transform: rotate(-90deg); }}
.review-section-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 16px;
    background: linear-gradient(135deg, #7c4dff, #448aff);
    color: white;
    font-weight: 600;
    font-size: 0.95em;
    cursor: pointer;
    user-select: none;
}}
.review-section-header .expand-icon {{
    transition: transform 0.3s;
    font-size: 0.8em;
}}
.review-section-body {{
    padding: 12px 16px;
}}
.review-section.review-skipped {{
    border-color: var(--border);
}}
.review-section.review-skipped .review-section-header {{
    background: var(--border);
    color: var(--text-secondary);
}}

/* ── Review Item ── */
.review-item {{
    padding: 12px;
    margin-bottom: 12px;
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    background: var(--bg);
}}
.review-item:last-child {{ margin-bottom: 8px; }}
.review-item-header {{
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
    flex-wrap: wrap;
}}
.review-turn-id {{
    font-weight: 600;
    font-size: 0.85em;
    color: var(--text-secondary);
    background: var(--border);
    padding: 2px 8px;
    border-radius: 10px;
}}
.review-score {{
    margin-left: auto;
    font-weight: 700;
    font-size: 0.85em;
}}
.score-high {{ color: #2e7d32; }}
.score-mid {{ color: #f57f17; }}
.score-low {{ color: #c62828; }}

.review-qa {{
    font-size: 0.88em;
    margin-bottom: 8px;
    padding: 8px;
    background: var(--bg-card);
    border-radius: var(--radius-sm);
}}
.review-q {{ margin-bottom: 4px; color: var(--user-accent); }}
.review-a {{ color: var(--assistant-accent); }}

.review-dims {{
    display: flex;
    flex-direction: column;
    gap: 6px;
    font-size: 0.85em;
}}
.review-dim {{
    padding: 4px 0;
}}
.review-dim-label {{
    font-weight: 600;
}}
.review-reasoning {{
    color: var(--text-secondary);
    font-size: 0.92em;
    margin: 2px 0 2px 20px;
    font-style: italic;
}}
.review-issue {{
    color: #e65100;
    font-size: 0.9em;
    margin-left: 20px;
}}
.review-suggestions {{
    margin-top: 8px;
    padding: 6px 10px;
    background: #e8f5e9;
    border-radius: var(--radius-sm);
    font-size: 0.85em;
}}
[data-theme="dark"] .review-suggestions {{
    background: #1b5e2020;
}}
.review-suggestions ul {{
    margin: 4px 0 0 16px;
    padding: 0;
}}
.review-suggestions li {{
    margin-bottom: 2px;
}}

/* ── Review Summary ── */
.review-summary {{
    padding: 12px;
    border: 1px dashed #7c4dff;
    border-radius: var(--radius-sm);
    margin-top: 4px;
}}
.review-summary-header {{
    font-weight: 700;
    font-size: 0.95em;
    margin-bottom: 8px;
    color: #7c4dff;
}}
[data-theme="dark"] .review-summary-header {{
    color: #b388ff;
}}
.review-summary-stats {{
    display: flex;
    gap: 16px;
    flex-wrap: wrap;
    font-size: 0.85em;
    margin-bottom: 8px;
    color: var(--text-secondary);
}}
.review-summary-stats span {{
    background: var(--border);
    padding: 2px 8px;
    border-radius: 10px;
}}
.review-summary-text {{
    font-size: 0.9em;
    line-height: 1.6;
}}
.review-issues-list {{
    font-size: 0.85em;
    color: #e65100;
    margin: 4px 0 8px 16px;
    padding: 0;
}}

/* ── Score Badges ── */
.badge-score-high {{
    background: #e8f5e9;
    color: #2e7d32;
    border: 1px solid #a5d6a7;
}}
.badge-score-mid {{
    background: #fff8e1;
    color: #f57f17;
    border: 1px solid #ffe082;
}}
.badge-score-low {{
    background: #ffebee;
    color: #c62828;
    border: 1px solid #ef9a9a;
}}
.badge-scenario {{
    background: rgba(255,255,255,0.2);
    color: white;
    font-size: 0.75em;
}}

/* ── Scroll to top ── */
.scroll-top {{
    position: fixed;
    bottom: 20px;
    right: 20px;
    background: var(--user-accent);
    color: white;
    border: none;
    border-radius: 50%;
    width: 40px;
    height: 40px;
    font-size: 1.2em;
    cursor: pointer;
    box-shadow: var(--shadow-hover);
    display: none;
    align-items: center;
    justify-content: center;
    z-index: 100;
}}

/* ── Responsive ── */
@media (max-width: 640px) {{
    body {{ padding: 10px; }}
    .session-header {{ flex-direction: column; gap: 8px; }}
    .session-body {{ padding: 10px; }}
    .turn {{ padding: 10px 12px; }}
    .stats {{ gap: 16px; }}
}}
</style>
</head>
<body>

<button class="theme-toggle" onclick="toggleTheme()">&#x1f319; / &#x2600;&#xfe0f;</button>

<div class="report-header">
    <h1>{title}</h1>
    <div class="report-meta">
        Conversation ID: {conversation_id} | 生成时间: {generated_at}
    </div>
    <div class="stats">
        <div class="stat-item">
            <span class="stat-value">{total_sessions}</span>
            <span class="stat-label">会话</span>
        </div>
        <div class="stat-item">
            <span class="stat-value">{total_turns}</span>
            <span class="stat-label">轮次</span>
        </div>
        <div class="stat-item">
            <span class="stat-value">{total_tool_calls}</span>
            <span class="stat-label">工具调用</span>
        </div>
        {review_stats_html}
    </div>
</div>

{sessions_html}

<button class="scroll-top" id="scrollTopBtn" onclick="window.scrollTo({{top:0,behavior:'smooth'}})">&#x2191;</button>

<script>
// Theme toggle
function toggleTheme() {{
    const html = document.documentElement;
    const current = html.getAttribute('data-theme');
    html.setAttribute('data-theme', current === 'dark' ? 'light' : 'dark');
    localStorage.setItem('theme', html.getAttribute('data-theme'));
}}
// Restore theme
(function() {{
    const saved = localStorage.getItem('theme');
    if (saved) document.documentElement.setAttribute('data-theme', saved);
}})();

// Session collapse/expand
function toggleSession(header) {{
    header.parentElement.classList.toggle('collapsed');
}}

// Scroll to top button
window.addEventListener('scroll', function() {{
    const btn = document.getElementById('scrollTopBtn');
    btn.style.display = window.scrollY > 300 ? 'flex' : 'none';
}});
</script>

</body>
</html>
"""
