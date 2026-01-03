# converter.py 覆盖率分析报告

## 当前覆盖率：54%

**未覆盖的行号**：13-14, 22-28, 59, 93, 106, 109-112, 122-158, 219-253

## 详细分析

### 1. 导入块（行 13-14, 22-28）

**未覆盖代码**：
```python
# 行 13-14: MinerU导入失败的情况
except ImportError:
    MINERU_AVAILABLE = False

# 行 22-28: PDF库导入失败的情况
except ImportError:
    PDFIUM_AVAILABLE = False
    try:
        from pdf2image import convert_from_path
        PDF2IMAGE_AVAILABLE = True
    except ImportError:
        PDF2IMAGE_AVAILABLE = False
```

**测试策略**：
- 这些是导入失败的处理，需要mock `ImportError`
- 可以使用 `@patch('builtins.__import__')` 来模拟导入失败
- 或者在实际没有这些库的环境中测试

**优先级**：🟡 中（错误处理代码，但实际环境中通常已安装）

---

### 2. 依赖检查错误处理（行 59）

**未覆盖代码**：
```python
# 行 56-59: _check_dependencies方法
def _check_dependencies(self):
    """检查依赖是否可用"""
    if not MINERU_AVAILABLE and not PDFIUM_AVAILABLE and not PDF2IMAGE_AVAILABLE:
        raise RuntimeError(
            "PDF转图片库未安装。请安装以下之一: "
            "mineru, pypdfium2, 或 pdf2image"
        )
```

**测试策略**：
- 需要mock所有三个库都不可用的情况
- 使用 `@patch` 装饰器设置 `MINERU_AVAILABLE = False`, `PDFIUM_AVAILABLE = False`, `PDF2IMAGE_AVAILABLE = False`
- 然后测试初始化时是否抛出 `RuntimeError`

**优先级**：🟡 中（错误处理，但实际环境中至少有一个库可用）

---

### 3. 默认输出目录处理（行 93）

**未覆盖代码**：
```python
# 行 91-96: convert_to_images方法中的默认输出目录
if output_dir is None:
    output_dir = self.output_dir or os.path.join(
        os.path.dirname(pdf_path),
        "images"
    )
```

**测试策略**：
- 测试当 `output_dir` 和 `self.output_dir` 都为 `None` 时
- 验证是否使用PDF文件所在目录的 `images` 子目录

**优先级**：🟢 高（常用功能）

---

### 4. MinerU转换分支（行 106）

**未覆盖代码**：
```python
# 行 105-106: 选择MinerU转换方法
if self.prefer_mineru and MINERU_AVAILABLE:
    return self._convert_with_mineru(pdf_path, output_dir, page_num, dpi)
```

**测试策略**：
- Mock `MINERU_AVAILABLE = True`
- Mock `load_images_from_pdf` 函数
- 测试 `prefer_mineru=True` 时是否调用MinerU方法

**优先级**：🟡 中（需要MinerU或复杂mock）

---

### 5. pdf2image转换分支（行 109-112）

**未覆盖代码**：
```python
# 行 109-112: 选择pdf2image转换方法和错误处理
elif PDF2IMAGE_AVAILABLE:
    return self._convert_with_pdf2image(pdf_path, output_dir, page_num, dpi)
else:
    raise RuntimeError("PDF转图片库不可用")
```

**测试策略**：
- Mock `MINERU_AVAILABLE = False`, `PDFIUM_AVAILABLE = False`, `PDF2IMAGE_AVAILABLE = True`
- Mock `convert_from_path` 函数
- 测试 `prefer_mineru=False` 时是否调用pdf2image方法
- 测试所有库都不可用时是否抛出错误

**优先级**：🟡 中（需要pdf2image或复杂mock）

---

### 6. _convert_with_mineru 方法（行 122-158）

**未覆盖代码**：整个方法

```python
def _convert_with_mineru(
    self,
    pdf_path: str,
    output_dir: str,
    page_num: Optional[int],
    dpi: int
) -> List[Dict[str, Any]]:
    """使用MinerU转换PDF为图片"""
    # ... 完整实现
```

**测试策略**：
- Mock `load_images_from_pdf` 函数
- 测试单页转换（`page_num` 不为None）
- 测试多页转换（`page_num` 为None）
- 测试图片为None的情况（跳过）
- 验证返回结果格式

**优先级**：🟡 中（需要MinerU或复杂mock）

---

### 7. _convert_with_pdf2image 方法（行 219-253）

**未覆盖代码**：整个方法

```python
def _convert_with_pdf2image(
    self,
    pdf_path: str,
    output_dir: str,
    page_num: Optional[int],
    dpi: int
) -> List[Dict[str, Any]]:
    """使用pdf2image转换PDF为图片"""
    # ... 完整实现
```

**测试策略**：
- Mock `convert_from_path` 函数
- 测试单页转换（`page_num` 不为None，first_page和last_page都设置）
- 测试多页转换（`page_num` 为None，first_page和last_page都为None）
- 验证返回结果格式

**优先级**：🟡 中（需要pdf2image或复杂mock）

---

## 测试优先级建议

### 高优先级（容易实现，覆盖常用功能）

1. ✅ **默认输出目录处理（行 93）**
   - 不需要复杂mock
   - 常用功能
   - 可以立即添加测试

### 中优先级（需要mock但可以实现）

2. ⚠️ **依赖检查错误处理（行 59）**
   - 需要mock三个库都不可用
   - 错误处理代码

3. ⚠️ **MinerU转换分支和方法（行 106, 122-158）**
   - 需要mock MinerU模块
   - 如果MinerU未安装，可以跳过

4. ⚠️ **pdf2image转换分支和方法（行 109-112, 219-253）**
   - 需要mock pdf2image模块
   - 如果pdf2image未安装，可以跳过

### 低优先级（导入错误处理）

5. ⚪ **导入错误处理（行 13-14, 22-28）**
   - 需要模拟ImportError
   - 实际环境中通常已安装这些库
   - 可以暂时跳过

---

## 具体测试建议

### 测试1：默认输出目录（高优先级）

```python
@patch('os.path.exists')
@patch('os.makedirs')
def test_convert_default_output_dir(self, mock_makedirs, mock_exists):
    """测试使用默认输出目录"""
    mock_exists.return_value = True
    
    # Mock PDF转换（使用pypdfium2，因为通常已安装）
    with patch('pypdfium2.PdfDocument') as mock_pdf:
        # ... mock设置 ...
        
        converter = PDFConverter()  # output_dir为None
        result = converter.convert_to_images("/path/to/test.pdf")
        
        # 验证使用了默认目录
        expected_dir = os.path.join("/path/to", "images")
        mock_makedirs.assert_called_with(expected_dir, exist_ok=True)
```

### 测试2：依赖检查错误（中优先级）

```python
@patch('src.pdf.converter.MINERU_AVAILABLE', False)
@patch('src.pdf.converter.PDFIUM_AVAILABLE', False)
@patch('src.pdf.converter.PDF2IMAGE_AVAILABLE', False)
def test_init_no_dependencies(self):
    """测试没有依赖时抛出错误"""
    # 需要重新导入模块以应用patch
    import importlib
    import src.pdf.converter as converter_module
    importlib.reload(converter_module)
    
    with pytest.raises(RuntimeError, match="PDF转图片库未安装"):
        converter_module.PDFConverter()
```

### 测试3：MinerU转换（中优先级，如果MinerU未安装可跳过）

```python
def test_convert_with_mineru(self, temp_dir):
    """测试使用MinerU转换"""
    try:
        import mineru
    except ImportError:
        pytest.skip("MinerU未安装")
    
    # 使用真实的MinerU或mock
    # ...
```

---

## 预期覆盖率提升

如果添加上述测试：

- **当前覆盖率**：54%
- **添加高优先级测试后**：约 58-60%
- **添加所有中优先级测试后**：约 75-80%
- **添加所有测试后**：约 85-90%

---

## 下一步行动

1. ✅ 先添加"默认输出目录"测试（容易实现）
2. ⚠️ 然后添加"依赖检查错误"测试（需要模块重载）
3. ⚠️ 最后完善MinerU和pdf2image的测试（需要复杂mock或真实依赖）

---

## 注意事项

1. **可选依赖**：MinerU和pdf2image是可选依赖，测试时如果未安装应该跳过
2. **模块重载**：修改模块级变量的测试需要重新加载模块
3. **Mock路径**：确保patch路径正确，指向实际使用的模块
4. **测试隔离**：每个测试应该独立，不依赖其他测试的状态

