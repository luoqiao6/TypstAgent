# 快速开始：PDF转Typst

这是将PDF转换为Typst格式的快速入门指南。

## 前置条件

✅ 已完成：
- [x] 安装Python依赖 (`pip install -r requirements.txt`)
- [x] 安装MinerU基础版本 (`pip install mineru`)
- [x] 安装Typst CLI (访问 https://typst.com/docs/reference/installation/)

## 第一步：配置大模型API

### 1. 创建配置文件

```bash
cp .env.example .env
```

### 2. 编辑 `.env` 文件

使用你喜欢的编辑器打开 `.env` 文件，填入你的API配置：

```bash
# 使用OpenAI API（推荐）
LLM_MODEL_ID=gpt-4
LLM_API_KEY=sk-your-api-key-here
LLM_BASE_URL=https://api.openai.com/v1
```

**获取API密钥**：
- OpenAI: https://platform.openai.com/api-keys
- 其他兼容服务: 参考服务提供商的文档

### 3. 验证配置

```bash
python examples/convert_pdf_to_typst.py --check
# 或直接运行脚本，它会自动检查配置
```

## 第二步：转换PDF

### 方式1: 使用示例脚本（最简单）

```bash
# 使用默认测试PDF
python examples/convert_pdf_to_typst.py

# 或指定你的PDF文件
python examples/convert_pdf_to_typst.py /path/to/your/file.pdf
```

### 方式2: 在Python代码中使用

```python
from src.agent import TypstAgent

# 创建智能体（自动从.env加载配置）
agent = TypstAgent()
agent.register_tools()

# 转换PDF
typst_code = agent.convert_pdf_to_typst(
    pdf_path="input.pdf",
    output_path="output.typ"
)

print("✅ 转换完成！")
```

## 第三步：查看结果

转换完成后，你会得到：

1. **Typst源代码文件** (`output.typ`)
   ```bash
   cat output.typ
   ```

2. **编译为PDF**（可选）
   ```bash
   typst compile output.typ output.pdf
   ```

## 转换流程说明

TypstAgent会自动执行以下步骤：

1. 📋 **PDF预处理**: 拆分PDF为单页，转换为图片
2. 📋 **生成计划**: 分析PDF结构，制定处理策略
3. 📋 **逐页处理**: 
   - 使用大模型分析每页内容
   - 生成Typst代码
   - 检查语法
   - 编译测试
   - 质量评估和优化
4. 📋 **文档整合**: 合并所有页面
5. 📋 **最终验证**: 验证完整文档

## 支持的API服务

- ✅ **OpenAI官方API** (推荐)
- ✅ **兼容OpenAI API的服务** (如本地部署的模型)
- ✅ **其他兼容服务** (需要配置兼容层)

## 需要帮助？

- 📖 详细配置说明: 查看 `docs/配置和使用指南.md`
- 🔧 安装问题: 查看 `快速安装指南.md`
- 💡 示例代码: 查看 `examples/` 目录

## 下一步

转换完成后，你可以：
- ✏️ 编辑和优化生成的Typst代码
- 🎨 调整排版和样式
- 📄 编译为PDF查看效果
- 🔄 重新转换优化结果

祝使用愉快！🎉

