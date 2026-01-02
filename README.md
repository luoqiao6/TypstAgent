# TypstAgent

PDF转Typst智能体系统 - 使用ReAct + Reflection混合架构

## 项目简介

TypstAgent是一个智能AI Agent，能够将PDF文档转换为Typst格式，精准还原原PDF的排版样式和内容。

## 架构设计

本项目采用ReAct + Reflection混合架构，包含四个核心层次：

1. **Layer 1: 规划层（Plan）** - 生成整体处理计划
2. **Layer 2: 执行层（ReAct）** - 工具调用和动态决策
3. **Layer 3: 优化层（Reflection）** - 质量评估和代码优化
4. **Layer 4: 整合层（Integration）** - 文档合并和最终验证

## 项目结构

```
TypstAgent/
├── src/
│   ├── __init__.py
│   ├── agent.py              # 主入口类
│   ├── core/                 # 核心组件
│   │   ├── llm_client.py     # LLM客户端
│   │   └── tool_executor.py  # 工具执行器
│   └── layers/               # 架构层次
│       ├── planner.py         # 规划层
│       ├── react_agent.py    # 执行层
│       ├── reflection_agent.py # 优化层
│       └── integrator.py      # 整合层
├── docs/                     # 文档
├── requirements.txt          # 依赖
├── .env.example             # 环境变量示例
└── README.md
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

### 3. 使用示例

```python
from src.agent import TypstAgent

# 创建智能体
agent = TypstAgent()

# 注册工具（需要实现）
agent.register_tools()

# 转换PDF
typst_code = agent.convert_pdf_to_typst(
    pdf_path="input.pdf",
    output_path="output.typ"
)
```

## 开发状态

当前版本为骨架实现，各层次的主要接口已定义，具体实现待完善。

## 许可证

MIT License

