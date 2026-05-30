# Plan

## Experiment
- gpt5.4
    - Benchmark 可信性实验
        1. 对话/场景真实性的人类评测
        2. Reviewer 与人工标注一致性
        3. 多次 rerun 的稳定性
    - 主实验：在相同的 backbone 下比较（最优先）
        1. 无显式记忆（真的需要吗？）
        2. 全上下文（这个不能是同 backbone）
        3. RAG
        4. mem0
        5. MemGPT（letta）
    - Strongly Advice：把同一批 MileTalk 对话转成离线 QA，证明当前不做离线 QA 的原因
    - 错误归因实验：出现的记忆错误是因为什么？
        - fail extract
        - fail recall
            - without remind
            - with remind
    - 跨 benchmark 对比实验 —— 这个不需要做吧，比如 mem0，MemGPT 这种经典框架在其他的 benchmark 肯定已经被报告了
    - QA vs. service
        - 我当前的想法是如果要证明很多记忆系统只会问答不会服务，那仍然需要增量开发
            - 在相同位置同时进行 QA 和服务测试，观察正确率变化
            - 增加足够的工具，确保更多的记忆可以通过服务调用

- opus 4.6 
    - 效率与成本分析 —— 可以融入到主实验中没问题
    - 消融实验：感觉很奇怪


## Writing

