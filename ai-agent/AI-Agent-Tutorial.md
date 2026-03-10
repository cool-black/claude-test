# AI Agent 教程资料

## 目录
1. [AI Agent 概述](#1-ai-agent-概述)
2. [核心概念](#2-核心概念)
3. [Agent 架构](#3-agent-架构)
4. [实践教程](#4-实践教程)
5. [学习资源](#5-学习资源)

---

## 1. AI Agent 概述

### 什么是 AI Agent？

AI Agent（人工智能代理）是一种能够**感知环境、做出决策并执行动作**的智能系统。与传统的 AI 模型不同，Agent 具有：

- **自主性**：能够独立运行，无需持续的人工干预
- **目标导向**：围绕特定目标进行规划和执行
- **交互能力**：与环境、用户和其他 Agent 进行交互
- **学习能力**：从经验中学习和改进

### AI Agent vs 传统 AI

| 特性 | 传统 AI | AI Agent |
|------|---------|----------|
| 交互方式 | 单次请求-响应 | 持续对话和协作 |
| 上下文记忆 | 有限或无 | 长期记忆维护 |
| 工具使用 | 通常内置 | 可动态调用外部工具 |
| 决策能力 | 基于规则 | 自主规划和推理 |

---

## 2. 核心概念

### 2.1 Agent 核心组件

```
┌─────────────────────────────────────────────────────────────┐
│                      AI Agent 架构                           │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   感知层      │  │   推理层      │  │   执行层      │      │
│  │  (Perception)│  │ (Reasoning)  │  │  (Action)    │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
│         │                 │                 │               │
│         ▼                 ▼                 ▼               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │                  记忆系统 (Memory)                    │   │
│  │     • 短期记忆 (Short-term)                          │   │
│  │     • 长期记忆 (Long-term)                           │   │
│  │     • 工作记忆 (Working Memory)                      │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 关键概念

#### 推理与规划 (Reasoning and Planning)
- **Chain-of-Thought (CoT)**：思维链，让模型逐步推理
- **ReAct**：推理+行动，交替进行思考和工具调用
- **Plan-and-Solve**：先规划，后执行

#### 记忆系统 (Memory)
```python
# 记忆类型示例
memory_types = {
    "short_term": "当前对话上下文",
    "long_term": "历史会话、用户偏好",
    "episodic": "特定事件和经历",
    "semantic": "事实性知识"
}
```

#### 工具使用 (Tool Use)
Agent 可以调用外部工具扩展能力：
- 搜索引擎
- 代码执行器
- 数据库查询
- API 调用
- 文件操作

---

## 3. Agent 架构

### 3.1 ReAct 架构（推理+行动）

```python
# ReAct 循环示例
class ReActAgent:
    def run(self, query):
        while not self.is_complete():
            # 1. 思考 (Thought)
            thought = self.reason(query)

            # 2. 行动 (Action)
            action = self.decide_action(thought)

            # 3. 观察 (Observation)
            observation = self.execute(action)

            # 4. 更新状态
            self.update_memory(thought, action, observation)

        return self.final_answer()
```

### 3.2 Multi-Agent 架构

```
┌────────────────────────────────────────────────────────────┐
│                     Multi-Agent 系统                        │
├────────────────────────────────────────────────────────────┤
│                                                            │
│   ┌──────────┐      ┌──────────┐      ┌──────────┐       │
│   │ Planner  │──────│ Executor │──────│ Reviewer │       │
│   │  规划Agent │      │ 执行Agent  │      │ 检查Agent  │       │
│   └────┬─────┘      └────┬─────┘      └────┬─────┘       │
│        │                 │                 │              │
│        └─────────────────┼─────────────────┘              │
│                          ▼                                │
│                   ┌──────────────┐                        │
│                   │  协调器 (Orchestrator) │              │
│                   └──────────────┘                        │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

---

## 4. 实践教程

### 4.1 简单 Agent 实现（Python）

```python
import json
from typing import List, Dict, Callable

class SimpleAgent:
    """简单的 ReAct Agent 实现"""

    def __init__(self, llm_client, tools: Dict[str, Callable]):
        self.llm = llm_client
        self.tools = tools
        self.memory = []

    def think(self, query: str) -> str:
        """推理步骤"""
        prompt = f"""
        你是一个智能助手。请分析问题并决定下一步行动。

        可用工具: {list(self.tools.keys())}
        历史: {self.memory}

        问题: {query}

        请按以下格式回复：
        思考: <你的思考过程>
        行动: <工具名称 或 FINAL_ANSWER>
        输入: <工具的输入>
        """
        return self.llm.complete(prompt)

    def act(self, action: str, action_input: str) -> str:
        """执行工具"""
        if action == "FINAL_ANSWER":
            return action_input

        if action in self.tools:
            try:
                return self.tools[action](action_input)
            except Exception as e:
                return f"错误: {str(e)}"

        return f"未知工具: {action}"

    def run(self, query: str, max_steps: int = 10) -> str:
        """运行 Agent"""
        self.memory.append(f"用户: {query}")

        for step in range(max_steps):
            # 思考
            response = self.think(query)

            # 解析响应
            thought = self._extract(response, "思考")
            action = self._extract(response, "行动")
            action_input = self._extract(response, "输入")

            print(f"步骤 {step + 1}:")
            print(f"  思考: {thought}")
            print(f"  行动: {action}")

            # 执行
            observation = self.act(action, action_input)
            print(f"  观察: {observation}")

            # 记录到记忆
            self.memory.append({
                "thought": thought,
                "action": action,
                "observation": observation
            })

            # 检查是否完成
            if action == "FINAL_ANSWER":
                return observation

        return "达到最大步数限制"

    def _extract(self, text: str, key: str) -> str:
        """从响应中提取字段"""
        for line in text.split('\n'):
            if line.startswith(f"{key}:"):
                return line.split(':', 1)[1].strip()
        return ""


# ========== 使用示例 ==========

# 定义工具
def search(query: str) -> str:
    """模拟搜索工具"""
    return f"搜索结果: 关于 '{query}' 的信息..."

def calculator(expression: str) -> str:
    """计算器工具"""
    try:
        return str(eval(expression))
    except:
        return "计算错误"

def get_weather(city: str) -> str:
    """天气查询工具"""
    return f"{city} 今天晴朗，25°C"

# 创建 Agent
tools = {
    "search": search,
    "calculator": calculator,
    "get_weather": get_weather
}

# agent = SimpleAgent(llm_client=your_llm, tools=tools)
# result = agent.run("北京今天天气怎么样？")
```

### 4.2 使用 LangChain 构建 Agent

```python
# 安装: pip install langchain langchain-openai

from langchain.agents import Tool, AgentExecutor, create_react_agent
from langchain_openai import ChatOpenAI
from langchain import hub

# 1. 定义工具
tools = [
    Tool(
        name="Search",
        func=search,
        description="用于搜索信息"
    ),
    Tool(
        name="Calculator",
        func=calculator,
        description="用于数学计算"
    )
]

# 2. 初始化 LLM
llm = ChatOpenAI(model="gpt-4", temperature=0)

# 3. 获取 ReAct Prompt
prompt = hub.pull("hwchase17/react")

# 4. 创建 Agent
agent = create_react_agent(llm, tools, prompt)

# 5. 创建执行器
agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    max_iterations=10
)

# 6. 运行
response = agent_executor.invoke({
    "input": "100的平方根乘以5是多少？"
})
print(response["output"])
```

### 4.3 使用 AutoGen 构建 Multi-Agent 系统

```python
# 安装: pip install pyautogen

import autogen

# 配置 LLM
config_list = [
    {
        "model": "gpt-4",
        "api_key": "your-api-key"
    }
]

# 创建 Agent
assistant = autogen.AssistantAgent(
    name="assistant",
    llm_config={"config_list": config_list}
)

user_proxy = autogen.UserProxyAgent(
    name="user_proxy",
    human_input_mode="NEVER",
    max_consecutive_auto_reply=10,
    code_execution_config={"work_dir": "coding"}
)

# 开始对话
user_proxy.initiate_chat(
    assistant,
    message="写一个Python程序，计算斐波那契数列前20项"
)
```

---

## 5. 学习资源

### 5.1 官方文档
- [LangChain 文档](https://python.langchain.com/)
- [AutoGen 文档](https://microsoft.github.io/autogen/)
- [LlamaIndex 文档](https://docs.llamaindex.ai/)
- [OpenAI Assistants API](https://platform.openai.com/docs/assistants)

### 5.2 推荐论文
1. **ReAct**: "ReAct: Synergizing Reasoning and Acting in Language Models" (2022)
2. **AutoGPT**: 自主 AI Agent 的开源实现
3. **Multi-Agent Collaboration**: "Communicative Agents for Software Development" (2023)
4. **Tool Learning**: "Tool Learning with Foundation Models" (2023)

### 5.3 开源项目
| 项目 | 描述 | GitHub |
|------|------|--------|
| LangChain | 构建 LLM 应用的框架 | langchain-ai/langchain |
| AutoGen | 微软的多 Agent 框架 | microsoft/autogen |
| MetaGPT | 多 Agent 协作框架 | geekan/MetaGPT |
| AutoGPT | 自主 AI Agent | Significant-Gravitas/AutoGPT |
| CrewAI | 多 Agent 编排框架 | joaomdmoura/crewAI |

### 5.4 在线课程
- [DeepLearning.AI: LangChain 课程](https://www.deeplearning.ai/short-courses/langchain-for-llm-application-development/)
- [LangChain Academy](https://github.com/langchain-ai/langchain-academy)

### 5.5 社区资源
- [Awesome AI Agents](https://github.com/e2b-dev/awesome-ai-agents)
- [LLM Agents 论文列表](https://github.com/woooodyy/llm-agent-paper)

---

## 附录：Agent 设计模式

### 模式 1: 反射模式 (Reflection)
```
Agent 生成输出 -> 自我批评 -> 改进输出
```

### 模式 2: 工具使用模式 (Tool Use)
```
用户请求 -> Agent 分析 -> 选择工具 -> 执行 -> 整合结果
```

### 模式 3: 规划模式 (Planning)
```
复杂任务 -> 分解为子任务 -> 顺序/并行执行 -> 合并结果
```

### 模式 4: 多 Agent 协作
```
协调 Agent -> 分发任务 -> 专业 Agent 处理 -> 汇总结果
```

---

> **提示**：AI Agent 领域发展迅速，建议关注最新论文和开源项目，持续学习新技术和最佳实践。

*最后更新: 2025年3月*
