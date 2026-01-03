"""
MinerU工具单元测试
测试MinerU工具的各个功能
"""
import os
import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import tempfile

from src.tools.base import BaseTool, ToolResult
from src.tools.mineru_tools import (
    MinerUTools,
    MinerUParseTool,
    MinerUClassifyTool,
    MinerUConvertToImageTool,
    MINERU_AVAILABLE
)


class TestMinerUParseTool:
    """MinerUParseTool测试类"""
    
    @pytest.fixture
    def tool(self):
        """创建工具实例"""
        return MinerUParseTool()
    
    @pytest.fixture
    def temp_pdf_file(self, tmp_path):
        """创建临时PDF文件"""
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(b"fake pdf content")
        return str(pdf_path)
    
    def test_init(self, tool):
        """测试初始化"""
        assert tool.name == "MinerUParse"
        assert "MinerU" in tool.description
    
    def test_validate_input_mineru_not_available(self, tool):
        """测试MinerU未安装时的验证"""
        with patch('src.tools.mineru_tools.MINERU_AVAILABLE', False):
            is_valid, error = tool.validate_input("test.pdf", 0)
            assert is_valid is False
            assert "MinerU未安装" in error
    
    def test_validate_input_file_not_exists(self, tool):
        """测试文件不存在时的验证"""
        if not MINERU_AVAILABLE:
            pytest.skip("MinerU未安装")
        
        is_valid, error = tool.validate_input("/nonexistent/file.pdf", 0)
        assert is_valid is False
        assert "不存在" in error
    
    def test_validate_input_invalid_page_num(self, tool, temp_pdf_file):
        """测试无效页码"""
        if not MINERU_AVAILABLE:
            pytest.skip("MinerU未安装")
        
        is_valid, error = tool.validate_input(temp_pdf_file, -1)
        assert is_valid is False
        assert "页码" in error
    
    def test_validate_input_success(self, tool, temp_pdf_file):
        """测试验证成功"""
        if not MINERU_AVAILABLE:
            pytest.skip("MinerU未安装")
        
        is_valid, error = tool.validate_input(temp_pdf_file, 0)
        assert is_valid is True
        assert error is None
    
    @patch('src.tools.mineru_tools.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    def test_execute_success(self, mock_open, tool, temp_pdf_file):
        """测试执行成功"""
        # Mock文件读取
        mock_file = MagicMock()
        mock_file.read.return_value = b"pdf bytes"
        mock_file.__enter__ = Mock(return_value=mock_file)
        mock_file.__exit__ = Mock(return_value=None)
        mock_open.return_value = mock_file
        
        # 如果MinerU未安装，需要先创建mock函数
        if not MINERU_AVAILABLE:
            # 直接mock模块中的函数
            with patch.object(tool, 'execute', wraps=tool.execute) as mock_execute:
                # 创建一个mock的hybrid_doc_analyze
                mock_analyze = MagicMock()
                mock_result = {'blocks': [], 'layout': {}}
                mock_analyze.return_value = [[mock_result]]
                
                # 临时注入mock函数
                import src.tools.mineru_tools as mineru_module
                original_analyze = getattr(mineru_module, 'hybrid_doc_analyze', None)
                mineru_module.hybrid_doc_analyze = mock_analyze
                
                try:
                    result = tool.execute(temp_pdf_file, page_num=0)
                    assert result.success is True
                    assert result.data == mock_result
                    assert 'pdf_path' in result.metadata
                    mock_analyze.assert_called_once()
                finally:
                    if original_analyze is not None:
                        mineru_module.hybrid_doc_analyze = original_analyze
        else:
            # MinerU已安装，使用正常测试
            with patch('src.tools.mineru_tools.hybrid_doc_analyze') as mock_analyze:
                mock_result = {'blocks': [], 'layout': {}}
                mock_analyze.return_value = [[mock_result]]
                
                result = tool.execute(temp_pdf_file, page_num=0)
                
                assert result.success is True
                assert result.data == mock_result
                assert 'pdf_path' in result.metadata
                mock_analyze.assert_called_once()
    
    @patch('src.tools.mineru_tools.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    def test_execute_page_out_of_range(self, mock_open, tool, temp_pdf_file):
        """测试页码超出范围"""
        mock_file = MagicMock()
        mock_file.read.return_value = b"pdf bytes"
        mock_file.__enter__ = Mock(return_value=mock_file)
        mock_file.__exit__ = Mock(return_value=None)
        mock_open.return_value = mock_file
        
        # 直接mock模块中的函数
        import src.tools.mineru_tools as mineru_module
        mock_analyze = MagicMock()
        mock_result = {'blocks': []}
        mock_analyze.return_value = [[mock_result]]  # 只有1页
        
        original_analyze = getattr(mineru_module, 'hybrid_doc_analyze', None)
        mineru_module.hybrid_doc_analyze = mock_analyze
        
        try:
            result = tool.execute(temp_pdf_file, page_num=1)
            assert result.success is False
            assert "超出范围" in result.error
        finally:
            if original_analyze is not None:
                mineru_module.hybrid_doc_analyze = original_analyze
            elif hasattr(mineru_module, 'hybrid_doc_analyze'):
                delattr(mineru_module, 'hybrid_doc_analyze')
    
    @patch('src.tools.mineru_tools.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    def test_execute_no_results(self, mock_open, tool, temp_pdf_file):
        """测试MinerU未返回结果"""
        mock_file = MagicMock()
        mock_file.read.return_value = b"pdf bytes"
        mock_file.__enter__ = Mock(return_value=mock_file)
        mock_file.__exit__ = Mock(return_value=None)
        mock_open.return_value = mock_file
        
        import src.tools.mineru_tools as mineru_module
        mock_analyze = MagicMock()
        mock_analyze.return_value = []  # 空结果
        
        original_analyze = getattr(mineru_module, 'hybrid_doc_analyze', None)
        mineru_module.hybrid_doc_analyze = mock_analyze
        
        try:
            result = tool.execute(temp_pdf_file, page_num=0)
            assert result.success is False
            assert "未返回结果" in result.error
        finally:
            if original_analyze is not None:
                mineru_module.hybrid_doc_analyze = original_analyze
            elif hasattr(mineru_module, 'hybrid_doc_analyze'):
                delattr(mineru_module, 'hybrid_doc_analyze')
    
    @patch('src.tools.mineru_tools.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    def test_execute_exception(self, mock_open, tool, temp_pdf_file):
        """测试执行时发生异常"""
        mock_open.side_effect = Exception("文件读取错误")
        
        result = tool.execute(temp_pdf_file, page_num=0)
        
        assert result.success is False
        assert "出错" in result.error


class TestMinerUClassifyTool:
    """MinerUClassifyTool测试类"""
    
    @pytest.fixture
    def tool(self):
        """创建工具实例"""
        return MinerUClassifyTool()
    
    @pytest.fixture
    def temp_pdf_file(self, tmp_path):
        """创建临时PDF文件"""
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(b"fake pdf content")
        return str(pdf_path)
    
    def test_init(self, tool):
        """测试初始化"""
        assert tool.name == "MinerUClassify"
        assert "PDF类型" in tool.description
    
    def test_validate_input_mineru_not_available(self, tool):
        """测试MinerU未安装时的验证"""
        with patch('src.tools.mineru_tools.MINERU_AVAILABLE', False):
            is_valid, error = tool.validate_input("test.pdf")
            assert is_valid is False
            assert "MinerU未安装" in error
    
    def test_validate_input_file_not_exists(self, tool):
        """测试文件不存在"""
        if not MINERU_AVAILABLE:
            pytest.skip("MinerU未安装")
        
        is_valid, error = tool.validate_input("/nonexistent/file.pdf")
        assert is_valid is False
        assert "不存在" in error
    
    @patch('src.tools.mineru_tools.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    def test_execute_txt_pdf(self, mock_open, tool, temp_pdf_file):
        """测试分类文本PDF"""
        mock_file = MagicMock()
        mock_file.read.return_value = b"pdf bytes"
        mock_file.__enter__ = Mock(return_value=mock_file)
        mock_file.__exit__ = Mock(return_value=None)
        mock_open.return_value = mock_file
        
        import src.tools.mineru_tools as mineru_module
        mock_classify = MagicMock()
        mock_classify.return_value = 'txt'
        
        original_classify = getattr(mineru_module, 'classify', None)
        mineru_module.classify = mock_classify
        
        try:
            result = tool.execute(temp_pdf_file)
            assert result.success is True
            assert result.data['type'] == 'txt'
            assert result.data['needs_ocr'] is False
            assert result.data['can_extract_text'] is True
            mock_classify.assert_called_once()
        finally:
            if original_classify is not None:
                mineru_module.classify = original_classify
            elif hasattr(mineru_module, 'classify'):
                delattr(mineru_module, 'classify')
    
    @patch('src.tools.mineru_tools.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    def test_execute_ocr_pdf(self, mock_open, tool, temp_pdf_file):
        """测试分类扫描PDF"""
        mock_file = MagicMock()
        mock_file.read.return_value = b"pdf bytes"
        mock_file.__enter__ = Mock(return_value=mock_file)
        mock_file.__exit__ = Mock(return_value=None)
        mock_open.return_value = mock_file
        
        import src.tools.mineru_tools as mineru_module
        mock_classify = MagicMock()
        mock_classify.return_value = 'ocr'
        
        original_classify = getattr(mineru_module, 'classify', None)
        mineru_module.classify = mock_classify
        
        try:
            result = tool.execute(temp_pdf_file)
            assert result.success is True
            assert result.data['type'] == 'ocr'
            assert result.data['needs_ocr'] is True
            assert result.data['can_extract_text'] is False
        finally:
            if original_classify is not None:
                mineru_module.classify = original_classify
            elif hasattr(mineru_module, 'classify'):
                delattr(mineru_module, 'classify')
    
    @patch('src.tools.mineru_tools.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    def test_execute_exception(self, mock_open, tool, temp_pdf_file):
        """测试执行时发生异常"""
        mock_open.side_effect = Exception("文件读取错误")
        
        result = tool.execute(temp_pdf_file)
        
        assert result.success is False
        assert "出错" in result.error


class TestMinerUConvertToImageTool:
    """MinerUConvertToImageTool测试类"""
    
    @pytest.fixture
    def tool(self):
        """创建工具实例"""
        return MinerUConvertToImageTool()
    
    @pytest.fixture
    def temp_pdf_file(self, tmp_path):
        """创建临时PDF文件"""
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(b"fake pdf content")
        return str(pdf_path)
    
    def test_init(self, tool):
        """测试初始化"""
        assert tool.name == "MinerUConvertToImage"
        assert "PDF页面转换为图片" in tool.description
    
    def test_validate_input_mineru_not_available(self, tool):
        """测试MinerU未安装时的验证"""
        with patch('src.tools.mineru_tools.MINERU_AVAILABLE', False):
            is_valid, error = tool.validate_input("test.pdf")
            assert is_valid is False
            assert "MinerU未安装" in error
    
    def test_validate_input_invalid_dpi(self, tool, temp_pdf_file):
        """测试无效DPI"""
        if not MINERU_AVAILABLE:
            pytest.skip("MinerU未安装")
        
        is_valid, error = tool.validate_input(temp_pdf_file, dpi=0)
        assert is_valid is False
        assert "DPI" in error
    
    @patch('src.tools.mineru_tools.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    @patch('pathlib.Path.mkdir')
    def test_execute_all_pages(
        self, mock_mkdir, mock_open, tool, temp_pdf_file, tmp_path
    ):
        """测试转换所有页面"""
        # Mock文件读取
        mock_file = MagicMock()
        mock_file.read.return_value = b"pdf bytes"
        mock_file.__enter__ = Mock(return_value=mock_file)
        mock_file.__exit__ = Mock(return_value=None)
        mock_open.return_value = mock_file
        
        # Mock PIL图片
        mock_pil_img = MagicMock()
        mock_pil_img.save = Mock()
        
        # Mock MinerU返回
        mock_pdf_doc = MagicMock()
        mock_pdf_doc.close = Mock()
        
        import src.tools.mineru_tools as mineru_module
        mock_load_images = MagicMock()
        mock_load_images.return_value = (
            [{'img_pil': mock_pil_img}, {'img_pil': mock_pil_img}],
            mock_pdf_doc
        )
        
        original_load_images = getattr(mineru_module, 'load_images_from_pdf', None)
        mineru_module.load_images_from_pdf = mock_load_images
        
        try:
            result = tool.execute(temp_pdf_file, page_num=None, dpi=300)
            
            assert result.success is True
            assert 'image_paths' in result.data
            assert result.data['count'] == 2
            mock_load_images.assert_called_once()
            mock_pdf_doc.close.assert_called_once()
        finally:
            if original_load_images is not None:
                mineru_module.load_images_from_pdf = original_load_images
            elif hasattr(mineru_module, 'load_images_from_pdf'):
                delattr(mineru_module, 'load_images_from_pdf')
    
    @patch('src.tools.mineru_tools.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    def test_execute_single_page(self, mock_open, tool, temp_pdf_file, tmp_path):
        """测试转换单页"""
        mock_file = MagicMock()
        mock_file.read.return_value = b"pdf bytes"
        mock_file.__enter__ = Mock(return_value=mock_file)
        mock_file.__exit__ = Mock(return_value=None)
        mock_open.return_value = mock_file
        
        mock_pil_img = MagicMock()
        mock_pil_img.save = Mock()
        mock_pdf_doc = MagicMock()
        mock_pdf_doc.close = Mock()
        
        import src.tools.mineru_tools as mineru_module
        mock_load_images = MagicMock()
        mock_load_images.return_value = ([{'img_pil': mock_pil_img}], mock_pdf_doc)
        
        original_load_images = getattr(mineru_module, 'load_images_from_pdf', None)
        mineru_module.load_images_from_pdf = mock_load_images
        
        try:
            result = tool.execute(temp_pdf_file, page_num=0, dpi=300)
            assert result.success is True
            assert result.data['count'] == 1
            # 验证调用参数
            call_kwargs = mock_load_images.call_args[1]
            assert call_kwargs['start_page_id'] == 0
            assert call_kwargs['end_page_id'] == 0
        finally:
            if original_load_images is not None:
                mineru_module.load_images_from_pdf = original_load_images
            elif hasattr(mineru_module, 'load_images_from_pdf'):
                delattr(mineru_module, 'load_images_from_pdf')
    
    @patch('src.tools.mineru_tools.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    def test_execute_no_images(self, mock_open, tool, temp_pdf_file):
        """测试没有图片返回"""
        mock_file = MagicMock()
        mock_file.read.return_value = b"pdf bytes"
        mock_file.__enter__ = Mock(return_value=mock_file)
        mock_file.__exit__ = Mock(return_value=None)
        mock_open.return_value = mock_file
        
        mock_pdf_doc = MagicMock()
        mock_pdf_doc.close = Mock()
        
        import src.tools.mineru_tools as mineru_module
        mock_load_images = MagicMock()
        mock_load_images.return_value = ([], mock_pdf_doc)
        
        original_load_images = getattr(mineru_module, 'load_images_from_pdf', None)
        mineru_module.load_images_from_pdf = mock_load_images
        
        try:
            result = tool.execute(temp_pdf_file, page_num=0)
            assert result.success is True
            assert result.data['count'] == 0
        finally:
            if original_load_images is not None:
                mineru_module.load_images_from_pdf = original_load_images
            elif hasattr(mineru_module, 'load_images_from_pdf'):
                delattr(mineru_module, 'load_images_from_pdf')
    
    @patch('src.tools.mineru_tools.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    def test_execute_image_none(self, mock_open, tool, temp_pdf_file):
        """测试图片为None的情况"""
        mock_file = MagicMock()
        mock_file.read.return_value = b"pdf bytes"
        mock_file.__enter__ = Mock(return_value=mock_file)
        mock_file.__exit__ = Mock(return_value=None)
        mock_open.return_value = mock_file
        
        mock_pdf_doc = MagicMock()
        mock_pdf_doc.close = Mock()
        
        import src.tools.mineru_tools as mineru_module
        mock_load_images = MagicMock()
        mock_load_images.return_value = ([{'img_pil': None}], mock_pdf_doc)
        
        original_load_images = getattr(mineru_module, 'load_images_from_pdf', None)
        mineru_module.load_images_from_pdf = mock_load_images
        
        try:
            result = tool.execute(temp_pdf_file, page_num=0)
            
            assert result.success is True
            assert result.data['count'] == 0  # None图片不会被保存
        finally:
            if original_load_images is not None:
                mineru_module.load_images_from_pdf = original_load_images
            elif hasattr(mineru_module, 'load_images_from_pdf'):
                delattr(mineru_module, 'load_images_from_pdf')
    
    @patch('src.tools.mineru_tools.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    def test_execute_exception(self, mock_open, tool, temp_pdf_file):
        """测试执行时发生异常"""
        mock_open.side_effect = Exception("文件读取错误")
        
        result = tool.execute(temp_pdf_file, page_num=0)
        
        assert result.success is False
        assert "出错" in result.error


class TestMinerUTools:
    """MinerUTools测试类"""
    
    def test_init(self):
        """测试初始化"""
        tools = MinerUTools()
        assert hasattr(tools, 'parse_tool')
        assert hasattr(tools, 'classify_tool')
        assert hasattr(tools, 'convert_to_image_tool')
    
    def test_get_all_tools(self):
        """测试获取所有工具"""
        tools = MinerUTools()
        all_tools = tools.get_all_tools()
        
        assert isinstance(all_tools, list)
        assert len(all_tools) == 3
        assert all(isinstance(tool, BaseTool) for tool in all_tools)
        assert all(tool.name in ["MinerUParse", "MinerUClassify", "MinerUConvertToImage"] 
                   for tool in all_tools)
    
    def test_is_available(self):
        """测试可用性检查"""
        available = MinerUTools.is_available()
        assert isinstance(available, bool)
        # 这个值取决于MinerU是否安装

