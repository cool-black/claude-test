"""
Simple AI Agent 演示
这是一个简化版的 ReAct Agent 实现，帮助理解 Agent 的核心原理
"""

from typing import List, Dict, Callable
import json


class SimpleAgent:
    """简单的 ReAct Agent 实现 - 推理+行动循环"""

    def __init__(self, tools: Dict[str, Callable]):
        self.tools = tools
        self.memory = []
        self.step_count = 0

    def think(self, query: str) -> Dict:
        """
        模拟 LLM 推理过程
        在实际应用中，这里会调用真实的 LLM API
        """
        print(f"\n🤔 思考中...")

        # 简单的规则匹配（实际应用中使用 LLM）
        query_lower = query.lower()

        # 分析用户意图
        if "天气" in query_lower or "weather" in query_lower:
            city = self._extract_city(query)
            return {
                "thought": f"用户想查询 {city} 的天气，我需要使用 get_weather 工具",
                "action": "get_weather",
                "action_input": city
            }

        elif "计算" in query_lower or "calculat" in query_lower or any(op in query for op in ["+", "-", "*", "/"]):
            # 提取数学表达式
            expression = self._extract_math(query)
            return {
                "thought": f"用户需要进行数学计算: {expression}",
                "action": "calculator",
                "action_input": expression
            }

        elif "搜索" in query_lower or "search" in query_lower or "查" in query_lower:
            return {
                "thought": "用户需要搜索信息，我应该使用 search 工具",
                "action": "search",
                "action_input": query
            }

        else:
            # 尝试直接回答
            return {
                "thought": "这是一个可以直接回答的问题",
                "action": "FINAL_ANSWER",
                "action_input": self._generate_answer(query)
            }

    def act(self, action: str, action_input: str) -> str:
        """执行工具"""
        if action == "FINAL_ANSWER":
            return action_input

        if action in self.tools:
            try:
                print(f"🔧 执行工具: {action}(\"{action_input}\")")
                result = self.tools[action](action_input)
                return result
            except Exception as e:
                return f"错误: {str(e)}"

        return f"未知工具: {action}"

    def run(self, query: str, max_steps: int = 5) -> str:
        """
        运行 Agent 主循环

        Args:
            query: 用户输入
            max_steps: 最大执行步数

        Returns:
            最终答案
        """
        print(f"\n{'='*50}")
        print(f"🚀 开始处理: \"{query}\"")
        print(f"{'='*50}")

        self.memory.append({"role": "user", "content": query})
        current_query = query

        for step in range(max_steps):
            self.step_count += 1
            print(f"\n📍 步骤 {step + 1}/{max_steps}")
            print("-" * 40)

            # 1. 思考
            decision = self.think(current_query)
            print(f"💭 思考: {decision['thought']}")
            print(f"🎯 行动: {decision['action']}")

            # 2. 执行
            observation = self.act(decision['action'], decision['action_input'])
            print(f"👁️  观察: {observation[:100]}{'...' if len(observation) > 100 else ''}")

            # 3. 记录记忆
            self.memory.append({
                "step": step + 1,
                "thought": decision['thought'],
                "action": decision['action'],
                "observation": observation
            })

            # 4. 检查是否完成
            if decision['action'] == "FINAL_ANSWER":
                print(f"\n✅ 任务完成!")
                print(f"{'='*50}")
                return observation

            # 更新查询为观察结果，用于下一步推理
            current_query = f"基于观察: {observation}，回答原始问题: {query}"

        return f"达到最大步数限制 ({max_steps})，最后观察: {observation}"

    # ========== 辅助方法 ==========

    def _extract_city(self, query: str) -> str:
        """从查询中提取城市名"""
        # 简单的关键词匹配
        keywords = ["北京", "上海", "广州", "深圳", "杭州", "纽约", "伦敦", "东京",
                   "beijing", "shanghai", "new york", "london", "tokyo"]
        for city in keywords:
            if city.lower() in query.lower():
                return city
        return "北京"  # 默认

    def _extract_math(self, query: str) -> str:
        """提取数学表达式"""
        # 简单的提取逻辑
        import re
        # 匹配数字和运算符
        match = re.search(r'[\d\+\-\*\/\(\)\.\s]+', query)
        if match:
            return match.group().strip()
        return "1+1"

    def _generate_answer(self, query: str) -> str:
        """生成直接回答"""
        responses = {
            "你好": "你好！我是一个简单的 AI Agent，可以帮助你查询天气、进行计算和搜索信息。",
            "hello": "Hello! I'm a simple AI Agent that can help with weather, calculations, and search.",
            "help": """我可以帮你：
1. 🌤️ 查询天气 - 说"北京天气怎么样"
2. 🧮 数学计算 - 说"计算 15 * 23"
3. 🔍 搜索信息 - 说"搜索 Python 教程""",
        }
        return responses.get(query.lower(), f"我收到了你的问题: \"{query}\"，但我需要更具体的工具来处理它。")

    def show_memory(self):
        """显示 Agent 的记忆"""
        print(f"\n📝 Agent 记忆 ({len(self.memory)} 条):")
        for item in self.memory:
            print(f"  - {item}")


# ========== 工具函数 ==========

def search(query: str) -> str:
    """搜索工具 - 模拟搜索功能"""
    mock_results = {
        "python": "Python 是一种高级编程语言，由 Guido van Rossum 于 1991 年创建。",
        "ai": "AI (人工智能) 是计算机科学的一个分支，致力于创建智能机器。",
        "agent": "AI Agent 是能够感知环境、做出决策并执行动作的智能系统。",
    }

    for key, value in mock_results.items():
        if key in query.lower():
            return f"搜索结果: {value}"

    return f"搜索结果: 找到关于 \"{query}\" 的 10 条相关信息...(模拟数据)"


def calculator(expression: str) -> str:
    """计算器工具"""
    try:
        # 安全计算：只允许数字和基本运算符
        allowed = set('0123456789+-*/(). ')
        if not all(c in allowed for c in expression):
            return "错误: 表达式包含非法字符"

        result = eval(expression)
        return f"计算结果: {expression} = {result}"
    except Exception as e:
        return f"计算错误: {str(e)}"


def get_weather(city: str) -> str:
    """天气查询工具 - 模拟数据"""
    weather_data = {
        "北京": "晴朗，25°C，空气质量良好",
        "上海": "多云，22°C，湿度65%",
        "广州": "小雨，28°C，记得带伞",
        "深圳": "阴天，26°C，微风",
        "杭州": "晴转多云，24°C",
        "beijing": "Sunny, 25°C, Good air quality",
        "shanghai": "Cloudy, 22°C, 65% humidity",
        "new york": "Rainy, 18°C, Windy",
        "london": "Overcast, 15°C, Light rain",
        "tokyo": "Clear, 20°C, Pleasant",
    }

    weather = weather_data.get(city, f"晴朗，24°C (模拟数据)")
    return f"{city} 天气: {weather}"


# ========== 主程序 ==========

def main():
    """主函数 - 运行 Agent 演示"""

    print("""
    ╔══════════════════════════════════════════════════════╗
    ║          🤖 Simple AI Agent 演示程序                  ║
    ╠══════════════════════════════════════════════════════╣
    ║  这是一个教学演示，展示 ReAct (推理+行动) 模式         ║
    ║                                                      ║
    ║  可用命令:                                            ║
    ║  - 天气: "北京天气", "上海天气怎么样"                  ║
    ║  - 计算: "15 * 23", "计算 100 / 4"                    ║
    ║  - 搜索: "搜索 Python 教程", "什么是 AI"               ║
    ║  - 其他: "你好", "help"                               ║
    ║  - 退出: "exit", "quit"                               ║
    ╚══════════════════════════════════════════════════════╝
    """)

    # 创建工具集
    tools = {
        "search": search,
        "calculator": calculator,
        "get_weather": get_weather
    }

    # 创建 Agent
    agent = SimpleAgent(tools)

    # 演示模式
    demo_queries = [
        "你好",
        "北京天气怎么样",
        "计算 15 * 23",
        "搜索 Python 是什么",
    ]

    print("\n🎬 运行预设演示...")
    print("=" * 50)

    for query in demo_queries:
        result = agent.run(query)
        print(f"\n📤 最终答案: {result}")
        print("\n" + "=" * 50)
        input("按 Enter 继续下一个演示...")

    # 交互模式
    print("\n\n💬 进入交互模式 (输入 'exit' 退出)")
    print("=" * 50)

    while True:
        try:
            user_input = input("\n👤 你: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ['exit', 'quit', '退出']:
                print("👋 再见!")
                break

            result = agent.run(user_input)
            print(f"\n🤖 Agent: {result}")

        except KeyboardInterrupt:
            print("\n👋 再见!")
            break
        except Exception as e:
            print(f"❌ 错误: {e}")


if __name__ == "__main__":
    main()
