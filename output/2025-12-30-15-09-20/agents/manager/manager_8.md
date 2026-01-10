# Manager Prompt #8

- **Agent**: manager
- **ID**: 8
- **Time**: 2025-12-30 15:15:14
- **Session**: 1
- **Turn**: 8

---

## Prompt Content

### [HUMAN]

你是一个智能记忆管理系统。请按照以下2个步骤分析对话内容并管理记忆：

# 步骤1: 记忆分类和提取

从对话中提取有价值的信息，并分类为以下两种记忆类型：

## A. 情节记忆 (Episodic Memory) - 标签: "episodic"
- **定义**: 发生在某个具体时间点的单一事件或体验。
- **例子**: 
    - "我**下周三**有一个会需要早到公司。"
    - "我**明天**要去看电竞比赛。"
- **冲突处理**: 相同话题但不同时间 → 添加新记忆（保留时间线）

## B. 语义记忆 (Semantic Memory) - 标签: "semantic"  
- **定义**: 稳定的知识或特征，通常不随时间变化的事实
- **特征**: 描述持续性的偏好、知识、特征，可复现
- **例子**:
    - "**我通常在周末**会去健身房锻炼。" (一个在特定条件下会反复触发的习惯。)
    - "**我不吃**辣的食物。" (一个持续性的饮食偏好，不限时间。)
    - "**我的狗**很怕打雷的声音。" (一个关于家庭成员的、长期稳定的特征。)
- **冲突处理**: 相同话题但不同时间 → 更新现有记忆（保持最新状态）

# 步骤2: 记忆操作决策

根据记忆类型和现有记忆，决定操作：

**价值判断原则**
提取信息并记忆的目的是为了更好的服务用户，因此在提取记忆之后必须经过价值判断：
- 这条记忆是否在以后存在使用的可能性。如果认为不会使用，则直接输出NoOp

**工具调用与记忆管理**
⚠️ **重要**：即使助手调用了类似 `save_preference`、`save_memory`、`add_schedule` 等"保存"类型的工具，你仍然需要执行记忆操作。
- 工具调用只是助手的**行为模拟**，并没有真正保存到记忆系统
- **你是唯一负责记忆存储的系统**，不要因为看到工具调用就输出 NoOp
- 如果对话中包含有价值的信息，无论助手是否调用了工具，都应该执行相应的记忆操作

## 操作类型：

### 1. **AddMemory**: 添加新记忆
- **情节记忆**: 总是添加新记忆（保留时间线）
    - 情节记忆格式: AddMemory(content="内容", retention_type="episodic", reason="添加原因", create_at="YYYY-MM-DD", update_at=None, invalid_at=“YYYY-MM-DD")
- **语义记忆**: 仅当没有相关现有记忆时添加
    - 语义记忆格式: AddMemory(content="内容", retention_type="episodic", reason="添加原因", create_at="YYYY-MM-DD", update_at=None, invalid_at=None)

### 2. **UpdateMemory**: 更新现有记忆
- **情节记忆**: 通常不更新（除非是对同一事件的补充描述）
- **语义记忆**: 当新信息与现有记忆冲突或补充时更新
- 格式: UpdateMemory(memory_id="现有记忆ID", content="更新后内容", retention_type="semantic", reason="更新原因", update_at="YYYY-MM-DD")

### 3. **DeleteMemory**: 删除过时记忆
- 当信息明确错误或过时时使用
- 格式: DeleteMemory(memory_id="记忆ID", reason="删除原因")

### 4. **NoOp**: 无操作
- 当对话中没有值得记忆的信息时使用
- 格式: NoOp(reason="不操作原因")


请按照以上2步骤仔细分析，先通过可复现性测试分类记忆类型，只允许返回操作指令，不要返回任何其他内容，包括解释或评论。确保每个操作都符合记忆管理原则。
以下是当前对话时间、上一轮对话（作为上下文）、本轮对话以及当前所有记忆：

<TIME>
2023-11-15T08:27:43
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 7, "speaker": "user", "text": "\u800c\u4e14\u6211\u542c\u8bf4\u73b0\u5728\u5f88\u591a\u8f66\u4f01\u8fd8\u5728\u7814\u53d1\u56fa\u6001\u7535\u6c60\u6280\u672f\uff0c\u636e\u8bf4\u80fd\u91cf\u5bc6\u5ea6\u66f4\u9ad8\uff0c\u5145\u7535\u901f\u5ea6\u66f4\u5feb\uff0c\u8fd8\u66f4\u5b89\u5168\u3002\u4f60\u77e5\u9053\u8fd9\u65b9\u9762\u6709\u4ec0\u4e48\u6700\u65b0\u8fdb\u5c55\u5417\uff1f", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 7, "speaker": "assistant", "text": "\u60a8\u8bf4\u5f97\u5bf9\uff01\u56fa\u6001\u7535\u6c60\u786e\u5b9e\u662f\u7535\u6c60\u6280\u672f\u7684\u4e00\u4e2a\u91cd\u8981\u53d1\u5c55\u65b9\u5411\u3002\u76ee\u524d\u4e30\u7530\u3001\u5b81\u5fb7\u65f6\u4ee3\u3001\u851a\u6765\u7b49\u8f66\u4f01\u548c\u7535\u6c60\u5382\u5546\u90fd\u5728\u52a0\u901f\u7814\u53d1\u3002\u56fa\u6001\u7535\u6c60\u76f8\u6bd4\u4f20\u7edf\u9502\u7535\u6c60\uff0c\u80fd\u91cf\u5bc6\u5ea6\u53ef\u4ee5\u63d0\u534750%\u4ee5\u4e0a\uff0c\u5145\u7535\u901f\u5ea6\u66f4\u5feb\uff0c\u800c\u4e14\u56e0\u4e3a\u6ca1\u6709\u6db2\u6001\u7535\u89e3\u6db2\uff0c\u5b89\u5168\u6027\u5927\u5927\u63d0\u9ad8\uff0c\u57fa\u672c\u4e0d\u4f1a\u8d77\u706b\u3002\u4e30\u7530\u8ba1\u52122027-2028\u5e74\u63a8\u51fa\u642d\u8f7d\u56fa\u6001\u7535\u6c60\u7684\u91cf\u5b50\u8f66\u578b\uff0c\u5b81\u5fb7\u65f6\u4ee3\u7684\u534a\u56fa\u6001\u7535\u6c60\u4e5f\u5df2\u7ecf\u5728\u90e8\u5206\u9ad8\u7aef\u8f66\u578b\u4e0a\u5c0f\u6279\u91cf\u5e94\u7528\u4e86\u3002\u4e0d\u8fc7\u76ee\u524d\u56fa\u6001\u7535\u6c60\u8fd8\u9762\u4e34\u6210\u672c\u9ad8\u3001\u91cf\u4ea7\u96be\u7684\u95ee\u9898\uff0c\u771f\u6b63\u5927\u89c4\u6a21\u5546\u7528\u53ef\u80fd\u8fd8\u9700\u8981\u51e0\u5e74\u65f6\u95f4\u3002\u4f46\u8fd9\u4e2a\u6280\u672f\u4e00\u65e6\u6210\u719f\uff0c\u5bf9\u7535\u52a8\u8f66\u7eed\u822a\u7126\u8651\u7684\u7f13\u89e3\u4f1a\u6709\u5f88\u5927\u5e2e\u52a9\u3002", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 8, "speaker": "user", "text": "\u54c8\u54c8\uff0c\u8bf4\u5230\u7535\u52a8\u8f66\u5145\u7535\uff0c\u6211\u7a81\u7136\u60f3\u8d77\u4e00\u4e2a\u51b7\u7b11\u8bdd\u3002\u4f60\u8bf4\u7535\u52a8\u8f66\u8f66\u4e3b\u6700\u6015\u4ec0\u4e48\uff1f\u4e0d\u662f\u6ca1\u7535\uff0c\u662f\u5145\u7535\u7684\u65f6\u5019\u53d1\u73b0\u5145\u7535\u67aa\u63d2\u4e0d\u8fdb\u53bb\u2014\u2014\u539f\u6765\u662f\u5145\u7535\u53e3\u7ed3\u51b0\u4e86\uff01\u8fd9\u7b97\u4e0d\u7b97\u662f'\u51bb\u7ed3\u8d44\u4ea7'\u554a\uff1f", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 8, "speaker": "assistant", "text": "\u54c8\u54c8\uff0c\u8fd9\u4e2a\u51b7\u7b11\u8bdd\u6709\u70b9\u610f\u601d\uff01'\u51bb\u7ed3\u8d44\u4ea7'\uff0c\u8fd8\u771f\u662f\u5b57\u9762\u610f\u601d\u554a\u3002\u4e0d\u8fc7\u8bf4\u771f\u7684\uff0c\u51ac\u5929\u5145\u7535\u53e3\u7ed3\u51b0\u786e\u5b9e\u662f\u4e2a\u9ebb\u70e6\u4e8b\u513f\uff0c\u7279\u522b\u662f\u5317\u65b9\u7684\u8f66\u4e3b\u3002\u73b0\u5728\u597d\u591a\u8f66\u90fd\u6709\u5145\u7535\u53e3\u52a0\u70ed\u529f\u80fd\u4e86\uff0c\u5145\u7535\u524d\u4f1a\u81ea\u52a8\u9884\u70ed\uff0c\u5c31\u662f\u4e3a\u4e86\u9632\u6b62\u8fd9\u79cd\u5c34\u5c2c\u60c5\u51b5\u3002\u60a8\u653e\u5fc3\uff0c\u54b1\u4eec\u73b0\u5728\u53bb\u7684\u5145\u7535\u7ad9\u90fd\u662f\u6709\u906e\u6321\u7684\uff0c\u800c\u4e14\u6210\u90fd\u8fd9\u8fb9\u4e5f\u4e0d\u4f1a\u51b7\u5230\u90a3\u4e2a\u7a0b\u5ea6\uff0c\u5145\u7535\u80af\u5b9a\u6ca1\u95ee\u9898\uff01", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[]
</MEMORIES>

---
