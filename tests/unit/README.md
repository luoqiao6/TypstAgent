# 单元测试说明

## 测试文件组织

### 核心模块测试

- **test_llm_client.py**: LLM客户端测试
- **test_tool_executor.py**: 工具执行器测试
- **test_planner.py**: 规划器测试
- **test_react_agent.py**: ReAct智能体测试
- **test_reflection_agent.py**: Reflection智能体测试
- **test_integrator.py**: 整合器测试
- **test_tools.py**: 工具基类和通用工具测试

### MinerU相关测试

- **test_mineru_tools.py**: MinerU工具完整测试
  - MinerUParseTool测试
  - MinerUClassifyTool测试
  - MinerUConvertToImageTool测试
  - MinerUTools集合测试

### PDF转换器测试

- **test_pdf_converter.py**: PDF转换器基础测试
- **test_pdf_converter_mineru.py**: MinerU转换方法测试
- **test_pdf_converter_pdf2image.py**: pdf2image转换方法测试
- **test_pdf_converter_imports.py**: 导入和依赖检查测试
- **test_pdf_converter_defaults.py**: 默认值处理测试

### Typst工具测试

- **test_typst_tools.py**: Typst工具测试

## 测试覆盖重点

### MinerU工具测试覆盖

1. **MinerUParseTool**
   - ✅ 输入验证（MinerU未安装、文件不存在、无效页码）
   - ✅ 执行成功场景
   - ✅ 页码超出范围
   - ✅ MinerU未返回结果
   - ✅ 异常处理

2. **MinerUClassifyTool**
   - ✅ 输入验证
   - ✅ 文本PDF分类
   - ✅ 扫描PDF分类
   - ✅ 异常处理

3. **MinerUConvertToImageTool**
   - ✅ 输入验证（MinerU未安装、文件不存在、无效DPI）
   - ✅ 转换所有页面
   - ✅ 转换单页
   - ✅ 空图片列表
   - ✅ 图片为None的情况
   - ✅ 异常处理

### PDF转换器MinerU功能测试覆盖

1. **MinerU转换方法**
   - ✅ 转换所有页面
   - ✅ 转换单页
   - ✅ 空图片列表
   - ✅ 图片为None
   - ✅ 混合图片（有效和None）
   - ✅ 异常处理
   - ✅ 自定义DPI

### PDF转换器pdf2image功能测试覆盖

1. **pdf2image转换方法**
   - ✅ 转换所有页面
   - ✅ 转换单页（正确的页码转换：0-based -> 1-based）
   - ✅ 空图片列表
   - ✅ 异常处理
   - ✅ 自定义DPI
   - ✅ 默认输出目录
   - ✅ 页面命名

2. **默认值处理**
   - ✅ 默认输出目录（PDF文件所在目录的images子目录）
   - ✅ 初始化时指定output_dir
   - ✅ 调用时覆盖output_dir
   - ✅ 默认DPI（300）
   - ✅ 初始化时指定DPI
   - ✅ 调用时覆盖DPI

3. **导入和依赖检查**
   - ✅ 所有库都不可用时的错误
   - ✅ 只有MinerU可用
   - ✅ 只有PDFium可用
   - ✅ 只有pdf2image可用
   - ✅ 错误消息内容

## Mock策略

### MinerU Mock

```python
@patch('src.tools.mineru_tools.MINERU_AVAILABLE', True)
@patch('src.tools.mineru_tools.hybrid_doc_analyze')
@patch('src.tools.mineru_tools.load_images_from_pdf')
@patch('builtins.open', create=True)
```

### pdf2image Mock

```python
@patch('src.pdf.converter.MINERU_AVAILABLE', False)
@patch('src.pdf.converter.PDFIUM_AVAILABLE', False)
@patch('src.pdf.converter.PDF2IMAGE_AVAILABLE', True)
@patch('src.pdf.converter.convert_from_path')
```

## 运行特定测试

```bash
# 运行MinerU工具测试
pytest tests/unit/test_mineru_tools.py -v

# 运行PDF转换器MinerU测试
pytest tests/unit/test_pdf_converter_mineru.py -v

# 运行PDF转换器pdf2image测试
pytest tests/unit/test_pdf_converter_pdf2image.py -v

# 运行所有PDF转换器相关测试
pytest tests/unit/test_pdf_converter*.py -v
```

## 注意事项

1. **可选依赖**: MinerU和pdf2image是可选依赖，测试使用Mock，不依赖真实安装
2. **跳过测试**: 如果MinerU未安装，某些测试会跳过（使用pytest.skip）
3. **Mock完整性**: 确保Mock所有外部依赖，包括文件操作、库调用等

