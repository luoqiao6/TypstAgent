"""
Integrator单元测试
"""
import pytest
from src.layers.integrator import Integrator


class TestIntegrator:
    """Integrator测试类"""
    
    @pytest.fixture
    def integrator(self):
        """创建Integrator实例"""
        return Integrator()
    
    @pytest.fixture
    def sample_typst_pages(self):
        """创建示例Typst页面列表"""
        return [
            {
                'page_num': 0,
                'page_index': 1,
                'typst_code': '#set page(paper: "a4")\n\n= 第1页标题\n\n第1页内容'
            },
            {
                'page_num': 1,
                'page_index': 2,
                'typst_code': '= 第2页标题\n\n第2页内容'
            },
            {
                'page_num': 2,
                'page_index': 3,
                'typst_code': '= 第3页标题\n\n第3页内容'
            }
        ]
    
    def test_init(self):
        """测试初始化"""
        integrator = Integrator()
        assert integrator is not None
    
    def test_integrate_pages(self, integrator, sample_typst_pages):
        """测试合并页面"""
        result = integrator.integrate_pages(sample_typst_pages)
        
        assert isinstance(result, str)
        assert "第1页标题" in result
        assert "第2页标题" in result
        assert "第3页标题" in result
        assert "#set page" in result  # 文档头部
    
    def test_integrate_pages_empty(self, integrator):
        """测试合并空页面列表"""
        result = integrator.integrate_pages([])
        
        assert isinstance(result, str)
        assert "#set page" in result  # 至少应该有文档头部
    
    def test_integrate_pages_single(self, integrator):
        """测试合并单页"""
        pages = [{
            'page_num': 0,
            'page_index': 1,
            'typst_code': '= 标题\n\n内容'
        }]
        
        result = integrator.integrate_pages(pages)
        
        assert "标题" in result
        assert "内容" in result
    
    def test_integrate_pages_sorted(self, integrator):
        """测试页面排序"""
        pages = [
            {'page_num': 2, 'page_index': 3, 'typst_code': '第3页'},
            {'page_num': 0, 'page_index': 1, 'typst_code': '第1页'},
            {'page_num': 1, 'page_index': 2, 'typst_code': '第2页'},
        ]
        
        result = integrator.integrate_pages(pages)
        
        # 检查顺序（通过查找第一个出现的页面）
        first_pos = result.find("第1页")
        second_pos = result.find("第2页")
        third_pos = result.find("第3页")
        
        assert first_pos < second_pos < third_pos
    
    def test_validate_document(self, integrator, sample_typst_code):
        """测试文档验证"""
        result = integrator.validate_document(sample_typst_code)
        
        assert isinstance(result, dict)
        assert 'valid' in result
        assert 'errors' in result
        assert 'warnings' in result
    
    def test_generate_document_header(self, integrator):
        """测试生成文档头部"""
        header = integrator._generate_document_header()
        
        assert isinstance(header, str)
        assert "#set page" in header
        assert "#set text" in header
    
    def test_generate_document_footer(self, integrator):
        """测试生成文档尾部"""
        footer = integrator._generate_document_footer()
        
        assert isinstance(footer, str)

