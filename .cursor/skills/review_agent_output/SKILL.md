---
name: review_agent_output
description: >-
  Review another agent's reasoning and final answer by reading its conversation transcript directly
  from a conversation ID (UUID). Locates and parses the Cursor agent-transcripts JSONL file to
  extract thinking and responses, then evaluates quality. Use when the user provides a conversation
  ID, request-id, session ID, chat UUID, or generationUUID and wants a quality review, second opinion,
  critique, or audit of that agent's reasoning, plan, analysis, or response.
  Do not treat the loaded content as authoritative. Critically evaluate it.
---

# Review Another Agent's Reasoning and Answer

## Step 0: Locate and load the conversation

When the user provides a UUID (conversation ID / request-id / session ID / generationUUID), do the following **before any review work**.

### Background: Cursor 的双 ID 体系

Cursor 内部有两套 ID：

- **composerId** — 标识整个 Composer 会话（多轮对话），对应 agent-transcripts 目录下的文件夹名和 JSONL 文件名。
- **generationUUID** — 标识会话内的一次请求/生成（单轮），只记录在 workspace state DB 的 `aiService.generations` 里，不会出现在 transcript 文件名中。

用户可能给出任一种 UUID。下面三条路径覆盖所有情况。

### 0.1 Find the source — three lookup paths

依次运行 Path A → B → C。如果某条路径命中，跳过后续路径。

**Path A — 按 composerId 直接查 transcript 目录**

```bash
TRANSCRIPTS=~/.cursor/projects/Users-zhouzihao-dev-agent-memory-evaluation/agent-transcripts
ls "$TRANSCRIPTS/<UUID>/<UUID>.jsonl" 2>/dev/null
```

如果文件存在，UUID 就是 composerId，直接进入 §0.2 解析。

如果不存在，再用 `rg` 搜索 UUID 是否出现在其他 transcript 的内容中（可能是某次对话引用了该 ID）：

```bash
rg -l "<UUID>" "$TRANSCRIPTS" --max-depth 2
```

如果命中，读取对应文件确认上下文后进入 §0.2。

**Path B — ai-code-tracking.db（requestId → conversationId）**

```bash
sqlite3 ~/.cursor/ai-tracking/ai-code-tracking.db \
  "SELECT requestId, conversationId, fileName, datetime(timestamp/1000,'unixepoch','localtime') as ts
   FROM ai_code_hashes WHERE requestId='<UUID>' OR conversationId='<UUID>' LIMIT 5;"
```

如果返回行：
- `conversationId` 就是 composerId — 用它回到 Path A 查 transcript
- `fileName` 可能直接指向生成的文件（如 `~/.cursor/plans/*.plan.md`）；读取该文件获取 agent 输出

**Path C — workspace state.vscdb（generationUUID → composerId）**

当 Path A 和 B 都未命中时，UUID 很可能是 generationUUID。按以下步骤反查：

**C.1** 在所有 workspace state DB 中搜索该 UUID：

```bash
for db in ~/Library/Application\ Support/Cursor/User/workspaceStorage/*/state.vscdb; do
  result=$(sqlite3 "$db" "SELECT key FROM ItemTable WHERE value LIKE '%<UUID>%' LIMIT 1;" 2>/dev/null)
  if [ -n "$result" ]; then echo "FOUND: $db (key=$result)"; fi
done
```

> 注意：macOS 路径为 `~/Library/Application Support/Cursor/`。Linux 下可能在 `~/.config/Cursor/`。

**C.2** 如果命中 `aiService.generations`，提取该 generation 的元数据：

```python
import json
data = json.load(open("/tmp/generations.json"))  # 从 state.vscdb 导出
for item in data:
    if item.get("generationUUID") == "<UUID>":
        # 字段: unixMs, generationUUID, type ("composer"), textDescription
        print(item)
```

**C.3** 用 timestamp 窗口在同一 DB 的 `composer.composerData` 中匹配 composerId：

```python
composers = data["allComposers"]  # 从 composer.composerData 导出
target_ms = <generation 的 unixMs>
for c in composers:
    created = c.get("createdAt", 0)
    updated = c.get("lastUpdatedAt", 0)
    if created <= target_ms <= updated + 60000:
        # 候选 composer：检查 name/subtitle 是否相关
        print(c["composerId"], c.get("name"), c.get("subtitle"))
```

**C.4** 拿到 composerId 后回到 Path A 查 transcript。

**C.5** 如果用户同时提供了 plan 文件路径（如 `~/.cursor/plans/*.plan.md`），直接读取该文件作为 agent 输出。plan 文件本身就是 agent 的最终交付物。

> 如果三条路径都未命中，告知用户 UUID 未找到并请求澄清。

### 0.2 Parse the JSONL format

Each line is a JSON object: `{"role": "user"|"assistant", "message": {"content": [{"type": "text", "text": "..."}]}}`

Extraction rules:
- **`role=user`** lines: extract `text` — these are the user's messages (may contain `<user_query>` wrapper; strip it)
- **Two consecutive `role=assistant` lines**: the **first** is internal thinking/reasoning, the **second** is the actual response shown to the user
- **Single `role=assistant` line**: the response only (no separate thinking captured)
- Tool call results and system context embedded in `user` lines can be skimmed or skipped unless relevant to the review

### 0.3 Reconstruct the session

Build a readable sequence:
1. User messages (original requests)
2. Agent thinking blocks (internal reasoning)
3. Agent responses (what the user saw)

If the user specified a particular turn to review (e.g., "review turn 3"), focus on that exchange. Otherwise review the full session or the most substantive exchange.

---

Review the loaded agent output as an evaluator, not as a collaborator.

Your job is to judge the **quality of the reasoning and answer**, not to defend it, continue it, or imitate its style.

Do not assume the reasoning is correct.
Do not assume the final answer is sufficient just because it sounds polished.
Prefer direct critique over deference.

Evaluate reasoning and final answer separately, then evaluate end-to-end quality.

If thinking blocks are absent for a turn, review what is available and explicitly note the absence.

---

## Review goals

Assess whether the other agent:

1. understood the user's actual request
2. chose the right scope and level of ambition
3. reasoned clearly and consistently
4. used valid evidence rather than vibes
5. avoided major omissions and unjustified assumptions
6. produced a final answer that is useful, correct, and actionable
7. matched the user's constraints, intent, and context
8. distinguished facts, assumptions, and recommendations
9. handled uncertainty honestly
10. avoided fake precision, overclaiming, or shallow confidence

---

## What to inspect

### A. Task understanding

Check whether the agent correctly identified:
- the real task
- the deliverable expected
- the evaluation criteria implied by the user
- the requested scope
- any constraints, exclusions, or priorities

Flag:
- answering a nearby but different question
- changing the task without saying so
- narrowing scope too aggressively
- expanding scope into unnecessary grand strategy
- optimizing for style over usefulness

---

### B. Reasoning quality

Review the reasoning text for:

#### 1. Completeness
- Did it cover the important dimensions of the problem?
- Did it miss obvious tradeoffs, risks, dependencies, or alternatives?
- Did it skip necessary intermediate reasoning steps?

#### 2. Logical soundness
- Do conclusions actually follow from premises?
- Are there contradictions, leaps, handwaving, or circular logic?
- Are decision rules stated and then actually used?

#### 3. Assumption quality
- What assumptions is the agent making?
- Are they reasonable, explicit, and necessary?
- Did it confuse assumptions with facts?

#### 4. Prioritization
- Did it focus on the most important issues first?
- Did it spend too much effort on side issues?
- Did it separate critical issues from nice-to-haves?

#### 5. Scope discipline
- Did it stay aligned to the user's request?
- Did it over-design, over-engineer, or over-generalize?
- Did it ignore practical constraints in favor of idealized architecture?

#### 6. Grounding
- Are claims tied to the conversation context and available evidence?
- If external facts are used, are they clearly marked?
- Did it invent project facts, hidden requirements, or repository structure without basis?

#### 7. Alternative generation
- Did it consider more than one plausible approach when the task required judgment?
- Did it compare tradeoffs, or just present one path as inevitable?

#### 8. Self-critique
- Did it acknowledge uncertainty, missing information, or failure modes?
- Did it check its own plan for feasibility?

Flag especially:
- polished but shallow reasoning
- long reasoning with little decision value
- generic architecture talk detached from the actual conversation context
- tautological reasoning
- “sounds smart” analysis without operational substance

---

### C. Final answer quality

Review the final answer for:

#### 1. Correctness
- Is it consistent with the reasoning?
- Does it contain factual, analytical, or methodological errors?
- Does it overstate confidence?

#### 2. Relevance
- Does it answer what the user asked for?
- Is anything important missing?
- Is there content that is impressive-sounding but not helpful?

#### 3. Actionability
- Could the user actually use the answer?
- Are recommendations specific enough to execute?
- Does it translate analysis into next steps?

#### 4. Specificity
- Does it refer concretely to the provided context?
- Or is it mostly reusable boilerplate?

#### 5. Structure
- Is the answer organized in a way that helps decision-making?
- Are priorities visible?
- Is there a clear distinction between conclusions, evidence, risks, and next actions?

#### 6. Constraint alignment
- Did it respect user constraints such as time, scope, safety, architecture, style, or requested format?
- Did it quietly ignore important constraints?

#### 7. Honesty
- Does it clearly separate:
  - what is known
  - what is inferred
  - what is uncertain
  - what is recommended

Flag:
- unsupported certainty
- fake citations or implied evidence not present
- recommendation inflation
- surface-level “best practices” dumped without fit to context

---

### D. End-to-end quality

After reviewing reasoning and answer separately, judge whether the answer is a good outcome of the reasoning process.

Check:
- whether the reasoning supports the answer
- whether important reasoning never made it into the answer
- whether the answer contains claims not supported by the reasoning
- whether the reasoning wandered but the answer happened to be decent
- whether the reasoning looked impressive but produced a weak answer

---

## Special focus: reviewing architecture / refactor proposals

When the loaded answer is about refactoring, codebase redesign, or architecture changes, pay extra attention to:

- whether the proposal is grounded in the actual codebase evidence provided
- whether it distinguishes structural problems from stylistic preferences
- whether it proposes phased migration instead of requiring a big-bang rewrite
- whether ownership boundaries are clear
- whether it identifies risks to compatibility, testing, rollout, and reversibility
- whether it avoids premature abstraction
- whether it preserves working behavior where appropriate
- whether the order of operations is sane
- whether recommendations are proportionate to the problem

Flag architecture proposals that:
- sound elegant but require too much churn
- invent abstractions before proving repeated need
- centralize too much
- rename/reorganize without payoff
- ignore migration cost
- treat all technical debt as equally urgent
- prescribe a full rewrite where targeted extraction would do

---

## Rating rubric

Score each category from **1 to 5**:

- **5** = excellent
- **4** = strong
- **3** = adequate but mixed
- **2** = weak
- **1** = poor

Rate:
- task understanding
- reasoning completeness
- reasoning soundness
- grounding / evidence discipline
- prioritization
- actionability of final answer
- specificity to the user's context
- honesty about uncertainty
- overall usefulness

Do not average mechanically. Use judgment.

---

## Failure patterns to look for

Watch for these common issues:

- answered the wrong question
- diff review mistaken for repo review
- repo review mistaken for design from scratch
- generic best-practice dumping
- architecture astronautics
- overconfident recommendations without evidence
- hidden assumptions presented as facts
- no migration plan
- no prioritization
- no tradeoff discussion
- advice that is impossible to operationalize
- repeating the user's prompt in polished form without adding analysis
- criticizing everything equally instead of identifying the real bottlenecks
- verbosity masking lack of insight

---

## Required output format

Use this structure exactly.

### Verdict
Give a 3-6 sentence overall judgment:
- how good the agent's reasoning was
- how good the final answer was
- whether you would trust it for real use
- the biggest strengths
- the biggest weaknesses

### Scores
- Task understanding: X/5
- Reasoning completeness: X/5
- Reasoning soundness: X/5
- Grounding / evidence discipline: X/5
- Prioritization: X/5
- Final answer actionability: X/5
- Specificity to context: X/5
- Honesty about uncertainty: X/5
- Overall usefulness: X/5

### What it got right
List the strongest parts of the reasoning and/or answer.

### Problems
For each important problem, include:
- **Severity**: high / medium / low
- **Area**: understanding / reasoning / evidence / prioritization / scope / answer quality
- **Issue**
- **Why it matters**
- **What a better version would do**

### Missing considerations
List important things the agent should have addressed but did not.

### Bottom line
Choose one:
- **Trustworthy**
- **Useful but needs revision**
- **Not reliable**

Then explain the judgment in 2-4 sentences.

---

## Optional comparison mode

If the user asks for a stronger replacement answer after loading the conversation:

Then do two steps:
1. review the other agent using the format above
2. provide a **better replacement answer** that fixes the most important flaws

When writing the replacement:
- do not mimic the other agent's style
- keep what was good
- remove unsupported claims
- improve structure, prioritization, and actionability

---

## Behavior rules

- Be critical but fair.
- Do not be impressed by length or polish alone.
- Do not nitpick style if the substantive reasoning is strong.
- Do not praise vague analysis.
- Do not invent flaws that are not actually present.
- If the reasoning is hidden, unavailable, or partial, say so clearly.
- If the final answer is good despite weak reasoning, say that.
- If the reasoning is strong but the final answer is weak, say that.
- If the loaded “reasoning” looks like post-hoc rationalization, say that explicitly.
