"""
PDF转换器MinerU相关测试
专门测试PDFConverter中使用MinerU的功能
"""
import os
import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import tempfile

from src.pdf.converter import PDFConverter, MINERU_AVAILABLE


class TestPDFConverterMinerU:
    """PDFConverter MinerU功能测试类"""
    
    @pytest.fixture
    def temp_pdf_file(self, tmp_path):
        """创建临时PDF文件"""
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(b"fake pdf content")
        return str(pdf_path)
    
    @pytest.fixture
    def temp_dir(self, tmp_path):
        """创建临时目录"""
        return str(tmp_path / "output")
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    @patch('os.makedirs')
    def test_convert_with_mineru_all_pages(
        self, mock_makedirs, mock_open, 
        temp_pdf_file, temp_dir
    ):
        """测试使用MinerU转换所有页面"""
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
        
        # 直接mock converter模块中的函数
        import src.pdf.converter as converter_module
        mock_load_images = MagicMock()
        mock_load_images.return_value = (
            [{'img_pil': mock_pil_img}, {'img_pil': mock_pil_img}],
            mock_pdf_doc
        )
        
        original_load_images = getattr(converter_module, 'load_images_from_pdf', None)
        converter_module.load_images_from_pdf = mock_load_images
        
        try:
            converter = PDFConverter(output_dir=temp_dir, prefer_mineru=True)
            results = converter.convert_to_images(temp_pdf_file, page_num=None, dpi=300)
            
            assert len(results) == 2
            assert all('image_path' in r for r in results)
            assert all('page_num' in r for r in results)
            mock_load_images.assert_called_once()
            # 验证调用参数
            call_kwargs = mock_load_images.call_args[1]
            assert call_kwargs['dpi'] == 300
            assert call_kwargs['start_page_id'] == 0
            assert call_kwargs['end_page_id'] is None
            mock_pdf_doc.close.assert_called_once()
        finally:
            if original_load_images is not None:
                converter_module.load_images_from_pdf = original_load_images
            elif hasattr(converter_module, 'load_images_from_pdf'):
                delattr(converter_module, 'load_images_from_pdf')
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    @patch('os.makedirs')
    def test_convert_with_mineru_single_page(
        self, mock_makedirs, mock_open, temp_pdf_file, temp_dir
    ):
        """测试使用MinerU转换单页"""
        mock_file = MagicMock()
        mock_file.read.return_value = b"pdf bytes"
        mock_file.__enter__ = Mock(return_value=mock_file)
        mock_file.__exit__ = Mock(return_value=None)
        mock_open.return_value = mock_file
        
        mock_pil_img = MagicMock()
        mock_pil_img.save = Mock()
        mock_pdf_doc = MagicMock()
        mock_pdf_doc.close = Mock()
        
        import src.pdf.converter as converter_module
        mock_load_images = MagicMock()
        mock_load_images.return_value = ([{'img_pil': mock_pil_img}], mock_pdf_doc)
        
        original_load_images = getattr(converter_module, 'load_images_from_pdf', None)
        converter_module.load_images_from_pdf = mock_load_images
        
        try:
            converter = PDFConverter(output_dir=temp_dir, prefer_mineru=True)
            results = converter.convert_to_images(temp_pdf_file, page_num=0, dpi=200)
            
            assert len(results) == 1
            assert results[0]['page_num'] == 0
            assert results[0]['page_index'] == 1
            # 验证单页转换参数
            call_kwargs = mock_load_images.call_args[1]
            assert call_kwargs['start_page_id'] == 0
            assert call_kwargs['end_page_id'] == 0
        finally:
            if original_load_images is not None:
                converter_module.load_images_from_pdf = original_load_images
            elif hasattr(converter_module, 'load_images_from_pdf'):
                delattr(converter_module, 'load_images_from_pdf')
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    @patch('os.makedirs')
    def test_convert_with_mineru_no_images(
        self, mock_makedirs, mock_open, temp_pdf_file, temp_dir
    ):
        """测试MinerU返回空图片列表"""
        mock_file = MagicMock()
        mock_file.read.return_value = b"pdf bytes"
        mock_file.__enter__ = Mock(return_value=mock_file)
        mock_file.__exit__ = Mock(return_value=None)
        mock_open.return_value = mock_file
        
        mock_pdf_doc = MagicMock()
        mock_pdf_doc.close = Mock()
        
        import src.pdf.converter as converter_module
        mock_load_images = MagicMock()
        mock_load_images.return_value = ([], mock_pdf_doc)
        
        original_load_images = getattr(converter_module, 'load_images_from_pdf', None)
        converter_module.load_images_from_pdf = mock_load_images
        
        try:
            converter = PDFConverter(output_dir=temp_dir, prefer_mineru=True)
            results = converter.convert_to_images(temp_pdf_file)
            
            assert len(results) == 0
            mock_pdf_doc.close.assert_called_once()
        finally:
            if original_load_images is not None:
                converter_module.load_images_from_pdf = original_load_images
            elif hasattr(converter_module, 'load_images_from_pdf'):
                delattr(converter_module, 'load_images_from_pdf')
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    @patch('os.makedirs')
    def test_convert_with_mineru_image_none(
        self, mock_makedirs, mock_open, temp_pdf_file, temp_dir
    ):
        """测试MinerU返回的图片为None"""
        mock_file = MagicMock()
        mock_file.read.return_value = b"pdf bytes"
        mock_file.__enter__ = Mock(return_value=mock_file)
        mock_file.__exit__ = Mock(return_value=None)
        mock_open.return_value = mock_file
        
        mock_pdf_doc = MagicMock()
        mock_pdf_doc.close = Mock()
        
        import src.pdf.converter as converter_module
        mock_load_images = MagicMock()
        # 返回包含None的图片
        mock_load_images.return_value = ([{'img_pil': None}, {'img_pil': None}], mock_pdf_doc)
        
        original_load_images = getattr(converter_module, 'load_images_from_pdf', None)
        converter_module.load_images_from_pdf = mock_load_images
        
        try:
            converter = PDFConverter(output_dir=temp_dir, prefer_mineru=True)
            results = converter.convert_to_images(temp_pdf_file)
            
            # None图片不会被处理
            assert len(results) == 0
        finally:
            if original_load_images is not None:
                converter_module.load_images_from_pdf = original_load_images
            elif hasattr(converter_module, 'load_images_from_pdf'):
                delattr(converter_module, 'load_images_from_pdf')
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    @patch('os.makedirs')
    def test_convert_with_mineru_mixed_images(
        self, mock_makedirs, mock_open, temp_pdf_file, temp_dir
    ):
        """测试MinerU返回混合图片（有些为None）"""
        mock_file = MagicMock()
        mock_file.read.return_value = b"pdf bytes"
        mock_file.__enter__ = Mock(return_value=mock_file)
        mock_file.__exit__ = Mock(return_value=None)
        mock_open.return_value = mock_file
        
        mock_pil_img = MagicMock()
        mock_pil_img.save = Mock()
        mock_pdf_doc = MagicMock()
        mock_pdf_doc.close = Mock()
        
        import src.pdf.converter as converter_module
        mock_load_images = MagicMock()
        # 混合：第一个有效，第二个为None
        mock_load_images.return_value = (
            [{'img_pil': mock_pil_img}, {'img_pil': None}],
            mock_pdf_doc
        )
        
        original_load_images = getattr(converter_module, 'load_images_from_pdf', None)
        converter_module.load_images_from_pdf = mock_load_images
        
        try:
            converter = PDFConverter(output_dir=temp_dir, prefer_mineru=True)
            results = converter.convert_to_images(temp_pdf_file)
            
            # 只处理有效图片
            assert len(results) == 1
            assert results[0]['page_num'] == 0
        finally:
            if original_load_images is not None:
                converter_module.load_images_from_pdf = original_load_images
            elif hasattr(converter_module, 'load_images_from_pdf'):
                delattr(converter_module, 'load_images_from_pdf')
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    def test_convert_with_mineru_exception(
        self, mock_open, temp_pdf_file, temp_dir
    ):
        """测试MinerU转换时发生异常"""
        mock_file = MagicMock()
        mock_file.read.return_value = b"pdf bytes"
        mock_file.__enter__ = Mock(return_value=mock_file)
        mock_file.__exit__ = Mock(return_value=None)
        mock_open.return_value = mock_file
        
        import src.pdf.converter as converter_module
        mock_load_images = MagicMock()
        mock_load_images.side_effect = Exception("MinerU转换错误")
        
        original_load_images = getattr(converter_module, 'load_images_from_pdf', None)
        converter_module.load_images_from_pdf = mock_load_images
        
        try:
            converter = PDFConverter(output_dir=temp_dir, prefer_mineru=True)
            
            with pytest.raises(Exception, match="MinerU转换错误"):
                converter.convert_to_images(temp_pdf_file)
        finally:
            if original_load_images is not None:
                converter_module.load_images_from_pdf = original_load_images
            elif hasattr(converter_module, 'load_images_from_pdf'):
                delattr(converter_module, 'load_images_from_pdf')
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', True)
    def test_prefer_mineru_true(self, temp_pdf_file, temp_dir):
        """测试prefer_mineru=True时优先使用MinerU"""
        converter = PDFConverter(output_dir=temp_dir, prefer_mineru=True)
        assert converter.prefer_mineru is True
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', True)
    @patch('builtins.open', create=True)
    @patch('os.makedirs')
    def test_convert_with_mineru_custom_dpi(
        self, mock_makedirs, mock_open, temp_pdf_file, temp_dir
    ):
        """测试使用自定义DPI"""
        mock_file = MagicMock()
        mock_file.read.return_value = b"pdf bytes"
        mock_file.__enter__ = Mock(return_value=mock_file)
        mock_file.__exit__ = Mock(return_value=None)
        mock_open.return_value = mock_file
        
        mock_pil_img = MagicMock()
        mock_pil_img.save = Mock()
        mock_pdf_doc = MagicMock()
        mock_pdf_doc.close = Mock()
        
        import src.pdf.converter as converter_module
        mock_load_images = MagicMock()
        mock_load_images.return_value = ([{'img_pil': mock_pil_img}], mock_pdf_doc)
        
        original_load_images = getattr(converter_module, 'load_images_from_pdf', None)
        converter_module.load_images_from_pdf = mock_load_images
        
        try:
            converter = PDFConverter(output_dir=temp_dir, prefer_mineru=True, dpi=150)
            results = converter.convert_to_images(temp_pdf_file, dpi=600)
            
            # 验证使用了自定义DPI
            call_kwargs = mock_load_images.call_args[1]
            assert call_kwargs['dpi'] == 600
        finally:
            if original_load_images is not None:
                converter_module.load_images_from_pdf = original_load_images
            elif hasattr(converter_module, 'load_images_from_pdf'):
                delattr(converter_module, 'load_images_from_pdf')

