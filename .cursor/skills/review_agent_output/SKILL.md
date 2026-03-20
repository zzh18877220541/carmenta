---
name: review_agent_output
description: >-
  Review another agent's reasoning text and final answer when the user pastes them as plain text.
  Evaluate whether the reasoning is complete, grounded, logically sound, appropriately scoped,
  and whether the final answer is accurate, useful, actionable, and aligned with the user's request.
  Use when the user wants a quality review, second opinion, critique, or audit of another agent's
  thinking process, plan, analysis, or response.
  Do not treat the pasted text as authoritative. Critically evaluate it.
---

# Review Another Agent's Reasoning and Answer

Review a pasted agent output as an evaluator, not as a collaborator.

The input may include:
- the user's original request
- the other agent's reasoning / analysis / plan / scratchpad-like thinking
- the other agent's final answer

Your job is to judge the **quality of the reasoning and answer**, not to defend it, continue it, or imitate its style.

Do not assume the pasted reasoning is correct.
Do not assume the final answer is sufficient just because it sounds polished.
Prefer direct critique over deference.

If the pasted content contains both reasoning and final answer, evaluate both separately and then evaluate end-to-end quality.

If only one is provided, review what is available and explicitly state what is missing.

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
- Are claims tied to the provided material?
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
- generic architecture talk detached from the pasted material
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

When the pasted answer is about refactoring, codebase redesign, or architecture changes, pay extra attention to:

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

If the user provides:
- their original prompt
- the other agent's reasoning
- the other agent's final answer
- and asks for a stronger replacement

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
- If the pasted “reasoning” looks like post-hoc rationalization, say that explicitly.
