"""
PDF预处理集成测试
"""
import pytest
from unittest.mock import patch, Mock
from pathlib import Path
import tempfile


class TestPDFPreprocessing:
    """PDF预处理集成测试"""
    
    @pytest.fixture
    def temp_dir(self):
        """创建临时目录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir
    
    @patch('src.pdf.splitter.PDFIUM_AVAILABLE', True)
    @patch('src.pdf.splitter.pdfium.PdfDocument')
    @patch('os.path.exists')
    def test_pdf_splitter_get_page_count(self, mock_exists, mock_pdf_doc_class, temp_dir):
        """测试PDF拆分器获取页数"""
        from src.pdf.splitter import PDFSplitter
        
        # Mock文件存在
        mock_exists.return_value = True
        
        # Mock PDF文档
        mock_doc = Mock()
        mock_doc.__len__ = Mock(return_value=10)
        mock_pdf_doc_class.return_value = mock_doc
        
        splitter = PDFSplitter()
        page_count = splitter.get_page_count("test.pdf")
        
        assert page_count == 10
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', True)
    @patch('src.pdf.converter.pdfium.PdfDocument')
    @patch('os.path.exists')
    @patch('os.makedirs')
    def test_pdf_converter_convert(self, mock_makedirs, mock_exists, mock_pdf_doc_class, temp_dir):
        """测试PDF转换器"""
        from src.pdf.converter import PDFConverter
        
        # Mock文件存在
        mock_exists.return_value = True
        
        # Mock PDF文档和页面
        mock_doc = Mock()
        mock_page = Mock()
        mock_bitmap = Mock()
        mock_pil_image = Mock()
        mock_pil_image.save = Mock()
        
        mock_bitmap.to_pil.return_value = mock_pil_image
        mock_page.render.return_value = mock_bitmap
        mock_doc.__len__ = Mock(return_value=1)
        mock_doc.__getitem__ = Mock(return_value=mock_page)
        mock_pdf_doc_class.return_value = mock_doc
        
        converter = PDFConverter(output_dir=temp_dir)
        images = converter.convert_to_images("test.pdf", output_dir=temp_dir)
        
        # 验证
        assert isinstance(images, list)
        if images:
            assert 'image_path' in images[0]
    
    @patch('src.pdf.preprocessor.PDFSplitter')
    @patch('src.pdf.preprocessor.PDFConverter')
    def test_pdf_preprocessor_preprocess(self, mock_converter_class, mock_splitter_class, temp_dir):
        """测试PDF预处理器"""
        from src.pdf.preprocessor import PDFPreprocessor
        
        # Mock拆分器和转换器
        mock_splitter = Mock()
        mock_splitter.get_pdf_info.return_value = {
            'total_pages': 2,
            'file_size': 1024
        }
        mock_splitter.split.return_value = [
            {'page_num': 0, 'pdf_path': 'page_1.pdf', 'page_index': 1},
            {'page_num': 1, 'pdf_path': 'page_2.pdf', 'page_index': 2}
        ]
        mock_splitter_class.return_value = mock_splitter
        
        mock_converter = Mock()
        mock_converter.convert_to_images.return_value = [
            {'page_num': 0, 'image_path': 'page_1.png', 'page_index': 1},
            {'page_num': 1, 'image_path': 'page_2.png', 'page_index': 2}
        ]
        mock_converter_class.return_value = mock_converter
        
        preprocessor = PDFPreprocessor(work_dir=temp_dir)
        
        # 需要Mock文件存在
        with patch('os.path.exists', return_value=True):
            with patch('os.makedirs'):
                result = preprocessor.preprocess("test.pdf", output_dir=temp_dir)
                
                assert 'total_pages' in result
                assert result['total_pages'] == 2
                assert len(result['split_pdfs']) == 2
                assert len(result['page_images']) == 2

