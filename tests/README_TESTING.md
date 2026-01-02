# 测试运行指南

## 快速开始

### 1. 运行检查脚本（推荐）

首先运行检查脚本，确认环境是否准备好：

```bash
python check_test_ready.py
```

如果所有检查通过，就可以运行测试了。

### 2. 安装依赖

```bash
# 安装所有依赖（包括测试依赖）
pip install -r requirements.txt

# 或者安装为开发包（推荐，确保导入路径正确）
pip install -e .
```

### 3. 运行测试

```bash
# 运行所有测试
pytest

# 运行单元测试
pytest tests/unit/ -v

# 运行集成测试
pytest tests/integration/ -v
```

## 准备工作清单

### ✅ 必需项

1. **Python 3.10+**
   ```bash
   python --version  # 应该显示 3.10 或更高
   ```

2. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **项目结构完整**
   - `src/` 目录存在
   - `tests/` 目录存在
   - `pytest.ini` 配置文件存在

### ⚠️ 推荐项

4. **使用虚拟环境**（推荐）
   ```bash
   python -m venv venv
   source venv/bin/activate  # macOS/Linux
   # 或
   venv\Scripts\activate    # Windows
   ```

5. **安装为开发包**（推荐）
   ```bash
   pip install -e .
   ```
   这样可以确保 `from src.xxx import xxx` 导入正确。

### 🔧 可选项

6. **环境变量**（可选）
   - 大部分测试使用Mock，**不需要真实API密钥**
   - 如果需要真实API测试，创建`.env`文件：
     ```bash
     cp .env.example .env
     # 编辑.env填入实际值
     ```

## 常见问题解决

### 问题1: 导入错误 `ModuleNotFoundError: No module named 'src'`

**解决方案**:
```bash
# 方式1: 安装为开发包（推荐）
pip install -e .

# 方式2: 设置PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"  # Linux/macOS
set PYTHONPATH=%PYTHONPATH%;%CD%          # Windows

# 方式3: 使用python -m pytest
python -m pytest
```

### 问题2: 依赖缺失

**解决方案**:
```bash
pip install -r requirements.txt
```

### 问题3: 环境变量错误

**解决方案**:
- 测试会自动设置测试环境变量（在`conftest.py`中）
- 如果仍有问题，检查`conftest.py`是否正确加载

### 问题4: pytest未找到

**解决方案**:
```bash
pip install pytest pytest-cov pytest-mock
```

## 测试命令参考

### 基本命令

```bash
# 运行所有测试
pytest

# 详细输出
pytest -v

# 更详细输出
pytest -vv

# 显示打印输出
pytest -s
```

### 运行特定测试

```bash
# 运行特定文件
pytest tests/unit/test_llm_client.py

# 运行特定测试类
pytest tests/unit/test_llm_client.py::TestLLMClient

# 运行特定测试方法
pytest tests/unit/test_llm_client.py::TestLLMClient::test_init
```

### 测试覆盖率

```bash
# 生成覆盖率报告
pytest --cov=src --cov-report=html

# 查看HTML报告
open htmlcov/index.html  # macOS
start htmlcov/index.html  # Windows
```

### 带标记的测试

```bash
# 只运行单元测试
pytest -m unit

# 只运行集成测试
pytest -m integration

# 跳过慢速测试
pytest -m "not slow"
```

## 验证测试环境

运行以下命令快速验证：

```bash
# 1. 检查Python版本
python --version

# 2. 检查依赖
pip list | grep pytest

# 3. 检查导入
python -c "from src.core.llm_client import LLMClient; print('✅ 导入成功')"

# 4. 运行一个简单测试
pytest tests/unit/test_tool_executor.py::TestToolExecutor::test_init -v
```

如果以上都成功，说明环境已准备好！

## 测试说明

### 测试使用Mock

- **LLM API调用**: 使用Mock，不需要真实API密钥
- **外部工具**: MinerU、Typst工具测试会检查可用性，不可用时跳过
- **文件系统**: 使用pytest的`tmp_path` fixture，自动清理

### 测试结构

- **单元测试** (`tests/unit/`): 测试单个模块
- **集成测试** (`tests/integration/`): 测试模块协作

### 测试标记

- `@pytest.mark.unit`: 单元测试
- `@pytest.mark.integration`: 集成测试
- `@pytest.mark.slow`: 慢速测试

## 下一步

测试通过后，可以：
1. 查看覆盖率报告，找出未测试的代码
2. 添加更多边界情况测试
3. 添加性能测试
4. 添加端到端测试（使用真实PDF文件）

## 获取帮助

- 查看 `tests/运行测试指南.md` 获取详细帮助
- 查看 `测试前检查清单.md` 了解检查项
- 运行 `python check_test_ready.py` 自动检查环境

