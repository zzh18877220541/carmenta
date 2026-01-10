# Manager Prompt #5

- **Agent**: manager
- **ID**: 5
- **Time**: 2025-12-30 15:13:48
- **Session**: 1
- **Turn**: 5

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
上一轮用户: {"id": 4, "speaker": "user", "text": "\u8bf4\u8d77\u6765\uff0c\u73b0\u5728\u7535\u52a8\u8f66\u7684\u5feb\u5145\u6280\u672f\u53d1\u5c55\u771f\u7684\u633a\u5feb\u7684\u3002\u6211\u8bb0\u5f97\u51e0\u5e74\u524d\u5145\u7535\u8fd8\u5f97\u7b49\u597d\u4e45\uff0c\u73b0\u5728\u8fd9\u79cd\u76f4\u6d41\u5feb\u5145\u57fa\u672c\u534a\u5c0f\u65f6\u5c31\u80fd\u5145\u523080%\u4e86\u5427\uff1f", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 4, "speaker": "assistant", "text": "\u5bf9\u7684\uff0c\u73b0\u5728\u5feb\u5145\u6280\u672f\u8fdb\u6b65\u786e\u5b9e\u5f88\u5927\uff01\u4e3b\u6d41\u7684\u5feb\u5145\u6869\u57fa\u672c\u90fd\u80fd\u505a\u5230\u534a\u5c0f\u65f6\u5145\u523080%\uff0c\u6709\u4e9b\u9ad8\u7aef\u8f66\u578b\u914d\u5408\u8d85\u5145\u6869\u751a\u81f315\u5206\u949f\u5c31\u80fd\u5145\u523080%\u4e86\u3002\u50cf\u7279\u65af\u62c9\u7684V3\u8d85\u5145\u3001\u5c0f\u9e4f\u7684S4\u8d85\u5145\u3001\u851a\u6765\u7684\u7b2c\u4e09\u4ee3\u6362\u7535\u7ad9\u914d\u5957\u7684\u8d85\u5145\u6869\uff0c\u529f\u7387\u90fd\u80fd\u8fbe\u5230250kW\u4ee5\u4e0a\u3002\u4e0d\u8fc7\u5b9e\u9645\u5145\u7535\u901f\u5ea6\u8fd8\u662f\u8981\u770b\u8f66\u8f86\u7684\u7535\u6c60\u7ba1\u7406\u7cfb\u7edf\u548c\u5f53\u65f6\u7684\u7535\u6c60\u6e29\u5ea6\uff0c\u51ac\u5929\u4f1a\u6162\u4e00\u4e9b\u3002", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 5, "speaker": "user", "text": "\u662f\u554a\uff0c\u800c\u4e14\u73b0\u5728\u4e0d\u5c11\u8f66\u4f01\u90fd\u5728\u7814\u53d1\u66f4\u5feb\u7684\u5145\u7535\u6280\u672f\u3002\u6211\u542c\u8bf4\u6700\u8fd1\u6709\u5bb6\u516c\u53f8\u63a8\u51fa\u4e86\u4ec0\u4e48800V\u9ad8\u538b\u5e73\u53f0\uff0c\u5145\u7535\u901f\u5ea6\u6bd4\u4ee5\u524d\u5feb\u4e86\u597d\u591a\u3002\u4f60\u4e86\u89e3\u8fd9\u65b9\u9762\u7684\u60c5\u51b5\u5417\uff1f", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 5, "speaker": "assistant", "text": "\u6ca1\u9519\uff01800V\u9ad8\u538b\u5e73\u53f0\u786e\u5b9e\u662f\u76ee\u524d\u5feb\u5145\u6280\u672f\u7684\u4e00\u4e2a\u91cd\u8981\u7a81\u7834\u3002\u50cf\u4fdd\u65f6\u6377Taycan\u3001\u5c0f\u9e4fG9\u3001\u7406\u60f3MEGA\u7b49\u8f66\u578b\u90fd\u91c7\u7528\u4e86800V\u67b6\u6784\uff0c\u76f8\u6bd4\u4f20\u7edf400V\u5e73\u53f0\uff0c\u5145\u7535\u529f\u7387\u53ef\u4ee5\u63d0\u5347\u4e00\u500d\u4ee5\u4e0a\uff0c\u6700\u9ad8\u80fd\u8fbe\u5230480kW\u3002\u8fd9\u6837\u7684\u8bdd\uff0c\u5145\u75355\u5206\u949f\u5c31\u80fd\u8865\u5145200\u591a\u516c\u91cc\u7eed\u822a\uff0c\u57fa\u672c\u4e0a\u559d\u676f\u5496\u5561\u7684\u65f6\u95f4\u5c31\u80fd\u641e\u5b9a\u3002\u4e0d\u8fc7800V\u5feb\u5145\u5bf9\u5145\u7535\u6869\u7684\u8981\u6c42\u4e5f\u66f4\u9ad8\uff0c\u76ee\u524d\u652f\u6301\u7684\u5145\u7535\u7ad9\u8fd8\u5728\u9010\u6b65\u94fa\u8bbe\u4e2d\uff0c\u4f46\u76f8\u4fe1\u672a\u6765\u4f1a\u8d8a\u6765\u8d8a\u666e\u53ca\u7684\u3002", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[]
</MEMORIES>

---
