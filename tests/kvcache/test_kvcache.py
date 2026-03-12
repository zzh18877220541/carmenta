#!/usr/bin/env python3
"""
KV Cache 效果测试

测试第三方 API 是否支持 KV Cache 优化。

原理：
    KV Cache 会缓存相同前缀（system message）的计算结果，
    后续请求只需计算新增部分，从而节省 token 费用。

测试方法：
    1. 发送带有长 system prompt 的请求
    2. 发送相同 system prompt + 不同 user message 的请求
    3. 比较两次请求的 token 使用情况，观察是否有 cache 命中

运行：
    cd tests/kvcache
    python test_kvcache.py

环境变量：
    API_KEY: API 密钥
    BASE_URL: API 基础 URL
    DEEPSEEK: 模型名称（如 deepseek-chat）
"""
import os
import sys
import time
import json
from pathlib import Path

# 添加项目根目录
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# 加载 .env 文件
from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

from openai import OpenAI


def get_output_file_path() -> Path:
    """将 KV cache 测试结果写到运行产物目录，避免污染 tracked 文件。"""
    output_dir = PROJECT_ROOT / "output" / "kvcache"
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir / "kvcache_test_result.json"


def create_long_system_prompt() -> str:
    """创建一个较长的 system prompt 用于测试"""
    base_rules = """
# 你是一个智能汽车助手

## 核心能力
你是一个专业的智能汽车语音助手，具备以下核心能力：
1. 车辆控制：空调、车窗、座椅、灯光、雨刷等
2. 导航服务：目的地搜索、路线规划、实时路况
3. 娱乐系统：音乐播放、广播、有声书
4. 信息查询：天气、新闻、日程、通讯录
5. 生活服务：停车场、加油站、充电站查找

## 交互规则
### 1. 响应风格
- 保持简洁明了，避免冗长解释
- 使用自然、友好的口语化表达
- 适当使用语气词，但不要过度
- 对于无法执行的请求，礼貌说明原因

### 2. 安全优先
- 驾驶相关操作需要确认安全
- 涉及隐私的操作需要确认
- 可能分散注意力的内容应简化

### 3. 上下文理解
- 记住用户偏好和历史交互
- 理解指代和省略
- 支持多轮对话和任务中断恢复

## 车辆状态
当前车辆状态如下：
- 电量：78%
- 续航：320km
- 车内温度：24°C
- 车外温度：18°C
- 空调状态：开启，制冷模式
- 音乐状态：播放中，《平凡之路》
- 导航状态：导航中，目的地：公司

## 用户档案
用户基本信息：
- 姓名：张先生
- 年龄：35岁
- 职业：软件工程师
- 家庭住址：北京市海淀区中关村南大街
- 公司地址：北京市朝阳区望京SOHO
- 常用充电站：特来电望京站、国网海淀站

用户偏好：
- 音乐偏好：华语流行、轻音乐
- 空调偏好：制冷24°C，风量中等
- 导航偏好：避开高速、实时路况
- 常去地点：健身房（每周三次）、父母家（每周末）

## 记忆内容
以下是需要记住的重要信息：
1. 用户今天下午3点有一个重要会议
2. 用户的妻子生日是下周六
3. 用户的车下个月需要保养
4. 用户喜欢在周五晚上去健身房
5. 用户每天早上8点出发上班

## 当前场景
场景名称：通勤-去公司
场景描述：工作日早晨，用户正在开车前往公司
当前时间：2025年1月13日 星期一 08:30
天气状况：晴，18°C，空气质量良好

## 可用工具
你可以使用以下工具来完成任务：
1. car_control(domain, action, params) - 车辆控制
2. start_navigation(destination) - 开始导航
3. control_media(action, params) - 媒体控制
4. get_weather(location, forecast_type) - 天气查询
5. search_poi(query, category) - POI搜索
6. send_message(contact, content) - 发送消息
7. set_reminder(content, time) - 设置提醒
8. calculate_date(expression) - 日期计算

## 响应格式
请根据用户输入，给出简洁、自然的回复。
如果需要调用工具，请在回复中说明正在执行的操作。
"""
    return base_rules


def test_kvcache():
    """测试 KV Cache 效果"""
    
    # 读取环境变量
    api_key = os.getenv("API_KEY")
    base_url = os.getenv("BASE_URL")
    model = os.getenv("DEEPSEEK", "deepseek-chat")
    
    if not api_key or not base_url:
        print("❌ 请设置 API_KEY 和 BASE_URL 环境变量")
        return
    
    print("=" * 60)
    print("KV Cache 效果测试")
    print("=" * 60)
    print(f"API Base URL: {base_url}")
    print(f"Model: {model}")
    print()
    
    client = OpenAI(api_key=api_key, base_url=base_url)
    
    # 创建长 system prompt
    system_prompt = create_long_system_prompt()
    print(f"📝 System Prompt 长度: {len(system_prompt)} 字符")
    print()
    
    # 测试问题列表
    test_questions = [
        "现在几点了？",
        "帮我把空调温度调低一点",
        "播放一首周杰伦的歌",
        "今天天气怎么样？",
        "我的车还能跑多远？",
    ]
    
    results = []
    
    for i, question in enumerate(test_questions, 1):
        print(f"🔄 测试 {i}/{len(test_questions)}: {question}")
        
        start_time = time.time()
        
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question}
            ],
            max_tokens=500,
            temperature=0.7,
        )
        
        elapsed = time.time() - start_time
        
        # 提取 token 使用信息
        usage = response.usage
        result = {
            "question": question,
            "prompt_tokens": usage.prompt_tokens,
            "completion_tokens": usage.completion_tokens,
            "total_tokens": usage.total_tokens,
            "elapsed_seconds": round(elapsed, 2),
            "response": response.choices[0].message.content[:100] + "..."
        }
        
        # 检查是否有缓存相关字段
        if hasattr(usage, 'prompt_cache_hit_tokens'):
            result["cache_hit_tokens"] = usage.prompt_cache_hit_tokens
        if hasattr(usage, 'prompt_cache_miss_tokens'):
            result["cache_miss_tokens"] = usage.prompt_cache_miss_tokens
        
        # DeepSeek 特有字段
        if hasattr(usage, 'prompt_tokens_details'):
            result["prompt_tokens_details"] = str(usage.prompt_tokens_details)
        
        results.append(result)
        
        # 打印结果
        print(f"   📊 Prompt Tokens: {usage.prompt_tokens}")
        print(f"   📊 Completion Tokens: {usage.completion_tokens}")
        if hasattr(usage, 'prompt_cache_hit_tokens'):
            print(f"   💾 Cache Hit Tokens: {usage.prompt_cache_hit_tokens}")
        if hasattr(usage, 'prompt_cache_miss_tokens'):
            print(f"   💾 Cache Miss Tokens: {usage.prompt_cache_miss_tokens}")
        print(f"   ⏱️  耗时: {elapsed:.2f}s")
        print()
        
        # 短暂等待，避免请求过快
        time.sleep(0.5)
    
    # 分析结果
    print("=" * 60)
    print("结果分析")
    print("=" * 60)
    
    # 检查 prompt_tokens 是否一致（应该相同，因为 system prompt 相同）
    prompt_tokens_list = [r["prompt_tokens"] for r in results]
    print(f"\n📊 Prompt Tokens 变化: {prompt_tokens_list}")
    
    if len(set(prompt_tokens_list)) == 1:
        print("   ✓ Prompt Tokens 一致，符合预期")
    else:
        print("   ⚠ Prompt Tokens 存在差异")
    
    # 检查是否有缓存命中
    if any("cache_hit_tokens" in r for r in results):
        print("\n💾 缓存命中情况:")
        for i, r in enumerate(results, 1):
            if "cache_hit_tokens" in r:
                hit = r.get("cache_hit_tokens", 0)
                miss = r.get("cache_miss_tokens", 0)
                hit_rate = (hit / (hit + miss) * 100) if (hit + miss) > 0 else 0
                print(f"   请求 {i}: 命中 {hit}, 未命中 {miss}, 命中率 {hit_rate:.1f}%")
        
        # 判断 KV Cache 是否生效
        first_hit = results[0].get("cache_hit_tokens", 0)
        last_hit = results[-1].get("cache_hit_tokens", 0)
        if last_hit > first_hit:
            print("\n✅ KV Cache 生效！后续请求有更多缓存命中")
        elif last_hit == first_hit and last_hit > 0:
            print("\n✅ KV Cache 生效！缓存持续命中")
        else:
            print("\n⚠ KV Cache 可能未生效或首次请求无缓存")
    else:
        print("\n⚠ API 未返回缓存相关字段，无法判断 KV Cache 是否生效")
        print("   可能需要检查 API 是否支持此功能")
    
    # 保存详细结果
    output_file = get_output_file_path()
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n📁 详细结果已保存至: {output_file}")
    
    # 打印原始 usage 对象以便调试
    print("\n" + "=" * 60)
    print("原始 Usage 对象（最后一次请求）")
    print("=" * 60)
    print(f"usage.__dict__: {response.usage.__dict__ if hasattr(response.usage, '__dict__') else 'N/A'}")
    print(f"usage (raw): {response.usage}")


def test_kvcache_with_delay():
    """
    带延迟的 KV Cache 测试
    
    测试缓存是否会在一段时间后失效
    """
    api_key = os.getenv("API_KEY")
    base_url = os.getenv("BASE_URL")
    model = os.getenv("DEEPSEEK", "deepseek-chat")
    
    if not api_key or not base_url:
        print("❌ 请设置 API_KEY 和 BASE_URL 环境变量")
        return
    
    print("\n" + "=" * 60)
    print("KV Cache 时效性测试")
    print("=" * 60)
    
    client = OpenAI(api_key=api_key, base_url=base_url)
    system_prompt = create_long_system_prompt()
    
    # 第一次请求
    print("\n🔄 第一次请求...")
    response1 = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": "你好"}
        ],
        max_tokens=100,
    )
    
    usage1 = response1.usage
    print(f"   Prompt Tokens: {usage1.prompt_tokens}")
    if hasattr(usage1, 'prompt_cache_hit_tokens'):
        print(f"   Cache Hit: {usage1.prompt_cache_hit_tokens}")
    
    # 等待一段时间
    delay = 5
    print(f"\n⏳ 等待 {delay} 秒...")
    time.sleep(delay)
    
    # 第二次请求
    print("\n🔄 第二次请求...")
    response2 = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": "谢谢"}
        ],
        max_tokens=100,
    )
    
    usage2 = response2.usage
    print(f"   Prompt Tokens: {usage2.prompt_tokens}")
    if hasattr(usage2, 'prompt_cache_hit_tokens'):
        print(f"   Cache Hit: {usage2.prompt_cache_hit_tokens}")
        
        if usage2.prompt_cache_hit_tokens > 0:
            print(f"\n✅ {delay} 秒后缓存仍然有效！")
        else:
            print(f"\n⚠ {delay} 秒后缓存可能已失效")


if __name__ == "__main__":
    test_kvcache()
    print("\n")
    test_kvcache_with_delay()
