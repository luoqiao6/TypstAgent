# PDF预处理模块说明

## 模块概述

PDF预处理模块提供PDF文件的拆分、转换等预处理功能，为后续的Typst转换做准备。

## 核心组件

### 1. PDFSplitter (PDF拆分器)

**文件**: `splitter.py`

**功能**:
- 将多页PDF拆分为单页PDF文件
- 获取PDF信息（页数、文件大小等）
- 支持指定页码范围拆分

**特性**:
- 支持多种PDF库：优先使用 `pypdfium2`，备选 `pypdf`
- 自动检测可用库
- 灵活的输出目录配置

**使用示例**:
```python
from src.pdf import PDFSplitter

splitter = PDFSplitter()

# 获取PDF信息
info = splitter.get_pdf_info("input.pdf")
print(f"总页数: {info['total_pages']}")

# 拆分PDF
split_pdfs = splitter.split(
    "input.pdf",
    output_dir="./output/split",
    start_page=0,
    end_page=None  # None表示到最后一页
)

for pdf_info in split_pdfs:
    print(f"第 {pdf_info['page_index']} 页: {pdf_info['pdf_path']}")
```

### 2. PDFConverter (PDF转换器)

**文件**: `converter.py`

**功能**:
- 将PDF页面转换为图片（PNG格式）
- 支持高DPI输出
- 支持单页或批量转换

**特性**:
- 优先使用MinerU（如果可用）
- 备选方案：`pypdfium2` 或 `pdf2image`
- 自动选择最佳转换方法
- 可配置DPI（默认300）

**使用示例**:
```python
from src.pdf import PDFConverter

converter = PDFConverter(dpi=300, prefer_mineru=True)

# 转换所有页面
images = converter.convert_to_images(
    "input.pdf",
    output_dir="./output/images"
)

# 转换单页
images = converter.convert_to_images(
    "input.pdf",
    output_dir="./output/images",
    page_num=0  # 转换第1页（从0开始）
)
```

### 3. PDFPreprocessor (PDF预处理器)

**文件**: `preprocessor.py`

**功能**:
- 整合PDF拆分和转换功能
- 提供统一的预处理接口
- 管理临时文件

**特性**:
- 一键完成所有预处理工作
- 自动管理临时文件
- 支持上下文管理器
- 提供页面信息查询接口

**使用示例**:
```python
from src.pdf import PDFPreprocessor

# 方式1: 普通使用
preprocessor = PDFPreprocessor(dpi=300)
result = preprocessor.preprocess("input.pdf", output_dir="./output")

# 获取页面信息
page_info = preprocessor.get_page_info(result, page_num=0)
print(f"第1页PDF: {page_info['pdf_path']}")
print(f"第1页图片: {page_info['image_path']}")

# 清理临时文件
preprocessor.cleanup()

# 方式2: 使用上下文管理器（自动清理）
with PDFPreprocessor(dpi=300) as preprocessor:
    result = preprocessor.preprocess("input.pdf")
    # 使用result...
    # 退出时自动清理临时文件
```

## 预处理结果结构

`preprocess()` 方法返回的结果字典结构：

```python
{
    'pdf_info': {
        'total_pages': int,
        'file_size': int,  # 字节
        'file_path': str
    },
    'split_pdfs': [
        {
            'page_num': int,      # 页码（从0开始）
            'pdf_path': str,      # 单页PDF路径
            'page_index': int     # 页面索引（从1开始）
        },
        ...
    ],
    'page_images': [
        {
            'page_num': int,      # 页码（从0开始）
            'image_path': str,    # 图片路径
            'page_index': int     # 页面索引（从1开始）
        },
        ...
    ],
    'work_dir': str,              # 工作目录
    'total_pages': int,           # 总页数
    'original_pdf_path': str      # 原始PDF路径
}
```

## 依赖要求

### 必需依赖（至少安装一个）

1. **pypdfium2** (推荐)
   ```bash
   pip install pypdfium2
   ```

2. **pypdf** (轻量级替代)
   ```bash
   pip install pypdf
   ```

3. **pdf2image** (需要poppler)
   ```bash
   pip install pdf2image
   # 还需要安装poppler: https://poppler.freedesktop.org/
   ```

### 可选依赖

- **MinerU**: 如果安装，将优先使用MinerU进行PDF转图片
  ```bash
  pip install mineru
  ```

## 工作流程

```
输入PDF
  ↓
PDFPreprocessor.preprocess()
  ↓
1. 获取PDF信息（页数、大小等）
  ↓
2. PDFSplitter.split() - 拆分为单页PDF
  ↓
3. PDFConverter.convert_to_images() - 转换为图片
  ↓
输出预处理结果（包含所有文件路径）
```

## 集成到TypstAgent

PDF预处理模块已集成到 `TypstAgent` 主类中：

```python
from src.agent import TypstAgent

agent = TypstAgent()
agent.register_tools()

# convert_pdf_to_typst会自动调用预处理
typst_code = agent.convert_pdf_to_typst("input.pdf", "output.typ")
```

## 注意事项

1. **临时文件管理**: 
   - 如果不指定 `work_dir`，会创建临时目录
   - 使用上下文管理器或手动调用 `cleanup()` 清理

2. **内存使用**:
   - 大PDF文件可能占用较多内存
   - 建议分批处理或使用流式处理

3. **文件路径**:
   - 所有路径都使用绝对路径
   - 确保有足够的磁盘空间

4. **错误处理**:
   - 所有方法都会抛出异常，需要适当处理
   - 建议使用try-except包装

## 扩展性

模块设计支持扩展：

1. **添加新的PDF库支持**: 在 `PDFSplitter` 或 `PDFConverter` 中添加新的实现方法
2. **自定义转换参数**: 通过构造函数参数配置
3. **自定义输出格式**: 修改保存逻辑

## 性能优化建议

1. **并行处理**: 可以并行转换多页（注意资源限制）
2. **缓存机制**: 缓存已处理的页面，避免重复处理
3. **增量处理**: 只处理变更的页面

