#!/usr/bin/env python3
"""
使用 LangChain 测试 KV Cache

这个测试更贴近项目实际使用方式（使用 LangChain 而非原生 OpenAI SDK）

运行：
    cd tests/kvcache
    python test_kvcache_langchain.py
"""
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# 加载 .env 文件
from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.callbacks import BaseCallbackHandler


class TokenUsageCallback(BaseCallbackHandler):
    """捕获 token 使用详情的回调"""
    
    def __init__(self):
        self.last_usage = None
        self.last_response = None
    
    def on_llm_end(self, response, **kwargs):
        self.last_response = response
        if hasattr(response, 'llm_output') and response.llm_output:
            self.last_usage = response.llm_output.get('token_usage', {})
            print(f"\n   📊 LangChain Token Usage: {self.last_usage}")


def main():
    api_key = os.getenv("API_KEY")
    base_url = os.getenv("BASE_URL")
    model = os.getenv("DEEPSEEK", "deepseek-chat")
    
    if not api_key or not base_url:
        print("❌ 请设置 API_KEY 和 BASE_URL 环境变量")
        return
    
    print("=" * 60)
    print("LangChain KV Cache 测试")
    print("=" * 60)
    print(f"Model: {model}")
    print()
    
    # 创建 LLM
    llm = ChatOpenAI(
        model=model,
        api_key=api_key,
        base_url=base_url,
        temperature=0.7,
        max_completion_tokens=500,
    )
    
    # 创建 prompt template（模拟 KV Cache 优化结构）
    system_prompt = """
# 智能汽车助手

## 核心规则
你是一个专业的智能汽车语音助手。请遵循以下规则：
1. 保持简洁明了的回复风格
2. 使用自然、友好的口语化表达
3. 对于无法执行的请求，礼貌说明原因
4. 记住用户偏好和历史交互

## 车辆状态
- 电量：78%
- 续航：320km
- 车内温度：24°C
- 空调状态：开启，制冷模式
- 音乐状态：播放中

## 用户档案
- 姓名：张先生
- 职业：软件工程师
- 音乐偏好：华语流行、轻音乐
- 空调偏好：制冷24°C

## 可用工具
1. car_control - 车辆控制
2. start_navigation - 开始导航
3. control_media - 媒体控制
4. get_weather - 天气查询

请根据用户输入给出简洁回复。
"""
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{question}"),
    ])
    
    chain = prompt | llm
    
    # 创建回调
    callback = TokenUsageCallback()
    
    # 测试问题
    questions = [
        "你好，我是谁？",
        "帮我开一下空调",
        "现在几点了？",
    ]
    
    for i, q in enumerate(questions, 1):
        print(f"\n🔄 测试 {i}: {q}")
        result = chain.invoke(
            {"question": q},
            config={"callbacks": [callback]}
        )
        print(f"   回复: {result.content[:80]}...")
        
        # 打印 response_metadata（可能包含更多细节）
        if hasattr(result, 'response_metadata'):
            meta = result.response_metadata
            print(f"   📋 Metadata keys: {list(meta.keys())}")
            if 'token_usage' in meta:
                print(f"   📊 Token Usage: {meta['token_usage']}")
    
    print("\n" + "=" * 60)
    print("注意：LangChain 的 token_usage 可能不包含缓存详情")
    print("建议同时运行 test_kvcache.py 查看原始 API 返回")
    print("=" * 60)


if __name__ == "__main__":
    main()
