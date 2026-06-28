# answer_generator 写入目标调研

- 接收到的调研任务：确认 `answer_generator` 会改哪些文件。
- 任务目的：区分生成器自身的读取依赖、内存返回值，以及 CLI 落盘时真实会覆盖的文件。
- 最终给到的结果：`miletalk/evaluation/workload_build/answer_generator.py` 本身不写文件；通过 `scripts/benchmark_generate_answers.py` 运行时，默认会写 `data/benchmark/profile_truth_pack.yaml` 和 `data/benchmark/schedule_answer_overrides.yaml`。

## 调研范围

- `miletalk/evaluation/workload_build/answer_generator.py`
- `scripts/benchmark_generate_answers.py`
- `miletalk/evaluation/benchmark/answer_bank.py`
- `rg` 搜索 `answer_generator`、`profile_truth_pack`、`schedule_answer_overrides`、`write_text` 等落盘路径

## 关键信息与依据

- `answer_generator.py` 定义的数据源只读：`data/preference_topic.yaml`、`data/procedural_topic.yaml`、`data/benchmark/reasoning_taxonomy.yaml`、`data/schedule_answer_pool.yaml`、`data/world/{city}/pois.json`，以及 `prompts/en/AnswerGenerator/*.md`。
- `AnswerGeneratorAgent.generate_all_answers()` 只返回内存结构：`preferences`、`procedurals`、`reasoning`、`schedule_overrides`。
- 真正写文件的是 `scripts/benchmark_generate_answers.py`：默认输出路径是 `data/benchmark/profile_truth_pack.yaml` 与 `data/benchmark/schedule_answer_overrides.yaml`，最终用 `Path.write_text()` 写入。
- 默认不传 `--overwrite` 时，脚本会先读已有 truth pack 和 schedule overrides，用作 avoid list，再把目标 profile 的结果合并回同两个输出文件；传 `--overwrite` 时不会加载旧数据，但仍会写同两个输出文件。
- `--truth-pack` 与 `--schedule` 可以把两个输出路径改到自定义位置；`--profiles` 只影响读取的 profile 输入，不是写入目标。

## 结论

默认命令影响的持久化文件只有两个：

- `data/benchmark/profile_truth_pack.yaml`
- `data/benchmark/schedule_answer_overrides.yaml`

`answer_generator.py` 读取的 topic、pool、world、prompt 文件不会被它直接修改。

## 可借鉴点

- 若只想确认 LLM 结果格式，可直接调用 `generate_all_answers()` 并不要运行 CLI 写盘段。
- 若想试跑且避免污染冻结数据，传 `--truth-pack /tmp/...yaml --schedule /tmp/...yaml`。

## 风险或不确定项

- 当前工作区里 `data/benchmark/schedule_answer_overrides.yaml` 已有未提交改动；运行默认 CLI 会在该脏文件基础上重写，容易混入已有本地变化。
- 模块导入时会初始化 LLM 单例；仅 import 生成器不会写文件，但会依赖当前 LLM 配置。
