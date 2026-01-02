# 工具模块说明

## 架构设计

工具模块采用**抽象层设计**，所有工具都继承自`BaseTool`抽象基类，便于后续切换实现方案。

```
BaseTool (抽象基类)
├── MinerUTools (MinerU工具集合)
│   ├── MinerUParseTool
│   ├── MinerUClassifyTool
│   └── MinerUConvertToImageTool
├── TypstTools (Typst工具集合)
│   ├── TypstCompileTool
│   └── TypstValidateTool
└── QualityTools (质量评估工具集合)
    └── CompareImagesTool
```

## 核心组件

### BaseTool (抽象基类)

**文件**: `base.py`

**功能**:
- 定义统一的工具接口
- 提供输入验证机制
- 标准化工具执行结果

**核心方法**:
- `execute(*args, **kwargs) -> ToolResult`: 执行工具（抽象方法，需子类实现）
- `validate_input(*args, **kwargs) -> tuple[bool, Optional[str]]`: 验证输入
- `get_info() -> Dict[str, str]`: 获取工具信息

**ToolResult数据结构**:
```python
@dataclass
class ToolResult:
    success: bool              # 是否成功
    data: Any = None           # 结果数据
    error: Optional[str] = None # 错误信息
    metadata: Optional[Dict] = None # 元数据
```

### MinerU工具

**文件**: `mineru_tools.py`

**工具列表**:

1. **MinerUParseTool**
   - 功能: 解析PDF页面，提取布局和内容
   - 输入: `pdf_path: str, page_num: int = 0`
   - 输出: 包含布局、文本、图片、表格等信息的字典

2. **MinerUClassifyTool**
   - 功能: 判断PDF类型（文本/扫描）
   - 输入: `pdf_path: str`
   - 输出: `{'type': 'txt'|'ocr', 'needs_ocr': bool, ...}`

3. **MinerUConvertToImageTool**
   - 功能: 将PDF页面转换为图片
   - 输入: `pdf_path: str, page_num: Optional[int] = None, dpi: int = 300`
   - 输出: 图片路径列表

**使用示例**:
```python
from src.tools import MinerUTools

mineru = MinerUTools()
result = mineru.parse_tool.execute("input.pdf", page_num=0)
if result.success:
    layout_data = result.data
```

### Typst工具

**文件**: `typst_tools.py`

**工具列表**:

1. **TypstCompileTool**
   - 功能: 编译Typst代码为PDF
   - 输入: `typst_code: str, output_path: Optional[str] = None`
   - 输出: PDF文件路径

2. **TypstValidateTool**
   - 功能: 验证Typst代码语法
   - 输入: `typst_code: str`
   - 输出: `{'valid': bool, 'errors': List[str]}`

**使用示例**:
```python
from src.tools import TypstTools

typst = TypstTools()
result = typst.validate_tool.execute("#set page(paper: 'a4')")
if result.success and result.data['valid']:
    print("语法正确")
```

### 质量评估工具

**文件**: `quality_tools.py`

**工具列表**:

1. **CompareImagesTool**
   - 功能: 对比两张图片的相似度
   - 输入: `original_path: str, generated_path: str`
   - 输出: `{'similarity': float, 'mse': float, 'needs_improvement': bool}`

**使用示例**:
```python
from src.tools import QualityTools

quality = QualityTools()
result = quality.compare_images_tool.execute("original.png", "generated.png")
if result.success:
    similarity = result.data['similarity']
    print(f"相似度: {similarity:.2%}")
```

## 工具注册

### 方式1: 使用ToolExecutor注册（推荐）

```python
from src.core.tool_executor import ToolExecutor
from src.tools import MinerUTools, TypstTools, QualityTools

executor = ToolExecutor()

# 注册MinerU工具
mineru = MinerUTools()
executor.register_tools(mineru.get_all_tools())

# 注册Typst工具
typst = TypstTools()
executor.register_tools(typst.get_all_tools())

# 注册质量评估工具
quality = QualityTools()
executor.register_tools(quality.get_all_tools())
```

### 方式2: 在TypstAgent中自动注册

```python
from src.agent import TypstAgent

agent = TypstAgent()
agent.register_tools()  # 自动注册所有可用工具
```

## 扩展新工具

### 步骤1: 创建工具类

```python
from src.tools.base import BaseTool, ToolResult

class MyCustomTool(BaseTool):
    def __init__(self):
        super().__init__(
            name="MyCustomTool",
            description="我的自定义工具描述"
        )
    
    def validate_input(self, input_param: str, *args, **kwargs):
        if not input_param:
            return False, "输入参数不能为空"
        return True, None
    
    def execute(self, input_param: str, *args, **kwargs) -> ToolResult:
        is_valid, error = self.validate_input(input_param)
        if not is_valid:
            return ToolResult(success=False, error=error)
        
        try:
            # 执行工具逻辑
            result_data = do_something(input_param)
            return ToolResult(
                success=True,
                data=result_data
            )
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"执行出错: {str(e)}"
            )
```

### 步骤2: 创建工具集合类

```python
class MyCustomTools:
    def __init__(self):
        self.my_tool = MyCustomTool()
    
    def get_all_tools(self):
        return [self.my_tool]
    
    @staticmethod
    def is_available():
        return True  # 检查依赖是否可用
```

### 步骤3: 注册工具

```python
from src.tools import MyCustomTools

tools = MyCustomTools()
executor.register_tools(tools.get_all_tools())
```

## 切换实现方案

由于使用了抽象层设计，可以轻松切换工具的具体实现：

### 示例: 切换PDF解析工具

```python
# 原实现：使用MinerU
class MinerUParseTool(BaseTool):
    def execute(self, pdf_path, page_num):
        # MinerU实现
        pass

# 新实现：使用其他库
class AlternativeParseTool(BaseTool):
    def execute(self, pdf_path, page_num):
        # 其他库实现
        pass

# 切换时只需修改工具注册
# executor.register_tool(tool=AlternativeParseTool())
```

## 工具可用性检查

所有工具集合都提供`is_available()`静态方法：

```python
from src.tools import MinerUTools, TypstTools, QualityTools

if MinerUTools.is_available():
    print("MinerU可用")
else:
    print("MinerU未安装")

if TypstTools.is_available():
    print("Typst可用")
else:
    print("Typst未安装")
```

## 错误处理

所有工具都返回`ToolResult`对象，统一处理成功/失败：

```python
result = tool.execute(...)

if result.success:
    # 处理成功结果
    data = result.data
    metadata = result.metadata
else:
    # 处理错误
    error_message = result.error
```

## 最佳实践

1. **始终使用BaseTool基类**: 保持接口一致性
2. **实现输入验证**: 在`validate_input`中检查参数
3. **返回ToolResult**: 统一的结果格式
4. **处理异常**: 在`execute`中捕获异常并返回错误
5. **提供可用性检查**: 实现`is_available()`方法
6. **文档完善**: 为每个工具提供清晰的描述

## 依赖要求

### MinerU工具
- `mineru>=2.7.0`
- `pypdfium2>=4.0.0`

### Typst工具
- `typst` CLI工具（需要单独安装）

### 质量评估工具
- `Pillow>=9.0.0`
- `numpy>=1.20.0`

