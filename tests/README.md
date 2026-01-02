# TypstAgent测试说明

## 测试结构

```
tests/
├── __init__.py
├── conftest.py              # pytest配置和fixtures
├── unit/                    # 单元测试
│   ├── __init__.py
│   ├── test_llm_client.py
│   ├── test_tool_executor.py
│   ├── test_planner.py
│   ├── test_react_agent.py
│   ├── test_reflection_agent.py
│   ├── test_integrator.py
│   └── test_tools.py
└── integration/             # 集成测试
    ├── __init__.py
    ├── test_full_workflow.py
    └── test_pdf_preprocessing.py
```

## 运行测试

### 运行所有测试

```bash
pytest
```

### 运行单元测试

```bash
pytest tests/unit/
```

### 运行集成测试

```bash
pytest tests/integration/
```

### 运行特定测试文件

```bash
pytest tests/unit/test_llm_client.py
```

### 运行特定测试类或方法

```bash
pytest tests/unit/test_llm_client.py::TestLLMClient::test_init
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

## 测试覆盖

### 单元测试覆盖

- ✅ LLMClient: 初始化、流式/非流式响应、错误处理
- ✅ ToolExecutor: 工具注册、执行、错误处理
- ✅ Planner: 计划生成、解析、默认计划
- ✅ ReActAgent: 输出解析、工具调用、流程控制
- ✅ ReflectionAgent: 反思、优化、迭代控制
- ✅ Integrator: 页面合并、文档验证
- ✅ 工具: BaseTool接口、MinerU工具、Typst工具

### 集成测试覆盖

- ✅ 完整转换流程
- ✅ 工具集成
- ✅ PDF预处理流程

## 测试数据

### Mock对象

测试使用Mock对象模拟：
- LLM API调用
- 外部工具（MinerU、Typst）
- 文件系统操作

### 测试文件

- 使用临时目录创建测试文件
- 不需要真实的PDF文件（使用Mock）
- 实际集成测试需要真实文件

## 编写新测试

### 单元测试示例

```python
def test_my_function():
    """测试我的函数"""
    # Arrange
    input_data = "test"
    
    # Act
    result = my_function(input_data)
    
    # Assert
    assert result == "expected"
```

### 使用Fixtures

```python
def test_with_fixture(sample_page_info):
    """使用fixture的测试"""
    assert sample_page_info['page_num'] == 0
```

### Mock外部依赖

```python
@patch('module.external_function')
def test_with_mock(mock_function):
    """使用Mock的测试"""
    mock_function.return_value = "mocked"
    result = my_function()
    assert result == "mocked"
```

## 测试标记

使用pytest标记来分类测试：

```python
@pytest.mark.unit
def test_unit_function():
    pass

@pytest.mark.integration
def test_integration_workflow():
    pass

@pytest.mark.slow
def test_slow_operation():
    pass

@pytest.mark.requires_mineru
def test_mineru_integration():
    pass
```

## 持续集成

测试可以在CI/CD流程中运行：

```yaml
# 示例GitHub Actions配置
- name: Run tests
  run: |
    pip install -r requirements.txt
    pip install pytest pytest-cov
    pytest --cov=src --cov-report=xml
```

## 注意事项

1. **Mock外部服务**: 所有LLM API调用都应该被Mock
2. **临时文件**: 使用pytest的tmp_path fixture
3. **环境变量**: 在conftest.py中设置测试环境变量
4. **测试隔离**: 每个测试应该独立，不依赖其他测试
5. **清理资源**: 使用fixtures自动清理临时资源

## 测试覆盖率

运行测试覆盖率报告：

```bash
pytest --cov=src --cov-report=html
```

查看HTML报告：

```bash
open htmlcov/index.html
```

## 故障排查

### 常见问题

1. **导入错误**: 确保PYTHONPATH包含项目根目录
2. **Mock不工作**: 检查patch路径是否正确
3. **文件不存在**: 使用tmp_path fixture创建临时文件

### 调试测试

```bash
# 详细输出
pytest -vv

# 打印输出
pytest -s

# 在失败时进入调试器
pytest --pdb
```

