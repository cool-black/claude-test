# AI Agent 框架实战指南

本指南介绍如何使用主流框架构建 AI Agent。

---

## 1. LangChain 框架

### 安装
```bash
pip install langchain langchain-openai
```

### 快速开始
```python
from langchain.agents import Tool, AgentExecutor, create_react_agent
from langchain_openai import ChatOpenAI
from langchain import hub

# 1. 定义工具
def search(query: str) -> str:
    """模拟搜索"""
    return f"搜索结果: {query}"

def calculator(expression: str) -> str:
    """计算器"""
    return str(eval(expression))

tools = [
    Tool(name="Search", func=search, description="搜索信息"),
    Tool(name="Calculator", func=calculator, description="数学计算")
]

# 2. 创建 Agent
llm = ChatOpenAI(model="gpt-4")
prompt = hub.pull("hwchase17/react")
agent = create_react_agent(llm, tools, prompt)

# 3. 执行
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
result = agent_executor.invoke({"input": "100的平方根是多少？"})
```

---

## 2. AutoGen 框架

### 安装
```bash
pip install pyautogen
```

### 多 Agent 对话
```python
import autogen

config_list = [{"model": "gpt-4", "api_key": "your-key"}]

# 创建 Agent
assistant = autogen.AssistantAgent(name="assistant", llm_config={"config_list": config_list})
user_proxy = autogen.UserProxyAgent(name="user_proxy", human_input_mode="NEVER")

# 对话
user_proxy.initiate_chat(assistant, message="写一段Python代码计算斐波那契数列")
```

---

## 3. CrewAI 框架

### 安装
```bash
pip install crewai
```

### 多 Agent 协作
```python
from crewai import Agent, Task, Crew

# 定义 Agent
researcher = Agent(
    role="研究员",
    goal="收集项目相关信息",
    backstory="你是一位专业的研究员",
    verbose=True
)

writer = Agent(
    role="写手",
    goal="撰写报告",
    backstory="你是一位技术写手",
    verbose=True
)

# 定义任务
task1 = Task(description="研究AI Agent最新进展", agent=researcher)
task2 = Task(description="撰写总结报告", agent=writer)

# 创建团队
crew = Crew(agents=[researcher, writer], tasks=[task1, task2])
result = crew.kickoff()
```

---

## 4. LlamaIndex

### 安装
```bash
pip install llama-index
```

### RAG + Agent
```python
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader
from llama_index.core.agent import ReActAgent
from llama_index.llms.openai import OpenAI

# 加载文档
documents = SimpleDirectoryReader("data").load_data()
index = VectorStoreIndex.from_documents(documents)

# 创建查询引擎
query_engine = index.as_query_engine()

# 创建 Agent
llm = OpenAI(model="gpt-4")
agent = ReActAgent.from_tools(
    [query_engine.as_tool()],
    llm=llm,
    verbose=True
)

# 查询
response = agent.chat("根据文档，什么是Agent？")
```

---

## 框架对比

| 框架 | 特点 | 适用场景 |
|------|------|----------|
| LangChain | 生态最完善 | 通用开发 |
| AutoGen | 多Agent对话 | 协作任务 |
| CrewAI | 角色定义清晰 | 工作流编排 |
| LlamaIndex | 数据索引强 | RAG应用 |

---

## 推荐学习路径

1. **入门**: 先理解 ReAct 模式，使用本教程的 simple_agent_demo.py
2. **进阶**: 学习 LangChain，构建第一个生产级 Agent
3. **深入**: 探索 Multi-Agent 框架如 AutoGen 或 CrewAI
4. **实战**: 结合实际业务场景，构建完整的 Agent 应用
