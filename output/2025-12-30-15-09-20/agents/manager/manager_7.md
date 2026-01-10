# Manager Prompt #7

- **Agent**: manager
- **ID**: 7
- **Time**: 2025-12-30 15:14:44
- **Session**: 1
- **Turn**: 7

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
上一轮用户: {"id": 6, "speaker": "user", "text": "\u786e\u5b9e\uff0c\u800c\u4e14\u6211\u89c9\u5f97\u73b0\u5728\u7535\u52a8\u8f66\u7684\u666e\u53ca\u5bf9\u57ce\u5e02\u73af\u5883\u6539\u5584\u771f\u7684\u633a\u660e\u663e\u7684\u3002\u4f60\u770b\u6210\u90fd\u8fd9\u4e24\u5e74\u7a7a\u6c14\u8d28\u91cf\u597d\u4e86\u4e0d\u5c11\uff0c\u867d\u7136\u4e0d\u80fd\u8bf4\u5168\u662f\u7535\u52a8\u8f66\u7684\u529f\u52b3\uff0c\u4f46\u80af\u5b9a\u4e5f\u6709\u8d21\u732e\u5427\uff1f\u6bd5\u7adf\u8def\u4e0a\u7684\u7535\u52a8\u8f66\u8d8a\u6765\u8d8a\u591a\u4e86\u3002", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 6, "speaker": "assistant", "text": "\u60a8\u8bf4\u5f97\u5bf9\uff01\u7535\u52a8\u8f66\u7684\u666e\u53ca\u786e\u5b9e\u5bf9\u6539\u5584\u57ce\u5e02\u7a7a\u6c14\u8d28\u91cf\u6709\u79ef\u6781\u4f5c\u7528\u3002\u6210\u90fd\u8fd9\u4e24\u5e74\u63a8\u5e7f\u65b0\u80fd\u6e90\u8f66\u529b\u5ea6\u633a\u5927\u7684\uff0c\u52a0\u4e0a\u516c\u4ea4\u3001\u51fa\u79df\u8f66\u4e5f\u5728\u9010\u6b65\u7535\u52a8\u5316\uff0c\u5c3e\u6c14\u6392\u653e\u786e\u5b9e\u5c11\u4e86\u4e0d\u5c11\u3002\u867d\u7136\u7a7a\u6c14\u8d28\u91cf\u6539\u5584\u662f\u591a\u65b9\u9762\u56e0\u7d20\u5171\u540c\u4f5c\u7528\u7684\u7ed3\u679c\uff0c\u6bd4\u5982\u5de5\u4e1a\u51cf\u6392\u3001\u626c\u5c18\u6cbb\u7406\u7b49\uff0c\u4f46\u65b0\u80fd\u6e90\u8f66\u7684\u8d21\u732e\u4e0d\u53ef\u5ffd\u89c6\u3002\u800c\u4e14\u7535\u52a8\u8f66\u5728\u884c\u9a76\u8fc7\u7a0b\u4e2d\u96f6\u6392\u653e\uff0c\u7279\u522b\u662f\u5728\u5e02\u533a\u8fd9\u79cd\u4eba\u53e3\u5bc6\u96c6\u7684\u5730\u65b9\uff0c\u5bf9\u51cf\u5c11PM2.5\u548c\u6c2e\u6c27\u5316\u7269\u7b49\u6c61\u67d3\u7269\u6548\u679c\u660e\u663e\u3002\u957f\u8fdc\u6765\u770b\uff0c\u968f\u7740\u7535\u52a8\u8f66\u4fdd\u6709\u91cf\u6301\u7eed\u589e\u957f\uff0c\u5bf9\u57ce\u5e02\u73af\u5883\u7684\u6b63\u9762\u5f71\u54cd\u4f1a\u8d8a\u6765\u8d8a\u5927\u3002", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 7, "speaker": "user", "text": "\u800c\u4e14\u6211\u542c\u8bf4\u73b0\u5728\u5f88\u591a\u8f66\u4f01\u8fd8\u5728\u7814\u53d1\u56fa\u6001\u7535\u6c60\u6280\u672f\uff0c\u636e\u8bf4\u80fd\u91cf\u5bc6\u5ea6\u66f4\u9ad8\uff0c\u5145\u7535\u901f\u5ea6\u66f4\u5feb\uff0c\u8fd8\u66f4\u5b89\u5168\u3002\u4f60\u77e5\u9053\u8fd9\u65b9\u9762\u6709\u4ec0\u4e48\u6700\u65b0\u8fdb\u5c55\u5417\uff1f", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 7, "speaker": "assistant", "text": "\u60a8\u8bf4\u5f97\u5bf9\uff01\u56fa\u6001\u7535\u6c60\u786e\u5b9e\u662f\u7535\u6c60\u6280\u672f\u7684\u4e00\u4e2a\u91cd\u8981\u53d1\u5c55\u65b9\u5411\u3002\u76ee\u524d\u4e30\u7530\u3001\u5b81\u5fb7\u65f6\u4ee3\u3001\u851a\u6765\u7b49\u8f66\u4f01\u548c\u7535\u6c60\u5382\u5546\u90fd\u5728\u52a0\u901f\u7814\u53d1\u3002\u56fa\u6001\u7535\u6c60\u76f8\u6bd4\u4f20\u7edf\u9502\u7535\u6c60\uff0c\u80fd\u91cf\u5bc6\u5ea6\u53ef\u4ee5\u63d0\u534750%\u4ee5\u4e0a\uff0c\u5145\u7535\u901f\u5ea6\u66f4\u5feb\uff0c\u800c\u4e14\u56e0\u4e3a\u6ca1\u6709\u6db2\u6001\u7535\u89e3\u6db2\uff0c\u5b89\u5168\u6027\u5927\u5927\u63d0\u9ad8\uff0c\u57fa\u672c\u4e0d\u4f1a\u8d77\u706b\u3002\u4e30\u7530\u8ba1\u52122027-2028\u5e74\u63a8\u51fa\u642d\u8f7d\u56fa\u6001\u7535\u6c60\u7684\u91cf\u5b50\u8f66\u578b\uff0c\u5b81\u5fb7\u65f6\u4ee3\u7684\u534a\u56fa\u6001\u7535\u6c60\u4e5f\u5df2\u7ecf\u5728\u90e8\u5206\u9ad8\u7aef\u8f66\u578b\u4e0a\u5c0f\u6279\u91cf\u5e94\u7528\u4e86\u3002\u4e0d\u8fc7\u76ee\u524d\u56fa\u6001\u7535\u6c60\u8fd8\u9762\u4e34\u6210\u672c\u9ad8\u3001\u91cf\u4ea7\u96be\u7684\u95ee\u9898\uff0c\u771f\u6b63\u5927\u89c4\u6a21\u5546\u7528\u53ef\u80fd\u8fd8\u9700\u8981\u51e0\u5e74\u65f6\u95f4\u3002\u4f46\u8fd9\u4e2a\u6280\u672f\u4e00\u65e6\u6210\u719f\uff0c\u5bf9\u7535\u52a8\u8f66\u7eed\u822a\u7126\u8651\u7684\u7f13\u89e3\u4f1a\u6709\u5f88\u5927\u5e2e\u52a9\u3002", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[]
</MEMORIES>

---
