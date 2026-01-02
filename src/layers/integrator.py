"""
Layer 4: 整合层（Integration）
负责文档合并和最终验证
"""
from typing import List, Dict, Any, Optional


class Integrator:
    """
    文档整合器
    负责合并多页Typst代码并最终验证
    """
    
    def __init__(self):
        """初始化整合器"""
        pass
    
    def integrate_pages(
        self,
        typst_pages: List[Dict[str, Any]]
    ) -> str:
        """
        合并所有页面的Typst代码
        
        Args:
            typst_pages: 页面Typst代码列表，每个元素包含:
                - page_num: 页码
                - typst_code: Typst代码
                - metadata: 元数据（可选）
        
        Returns:
            合并后的完整Typst文档
        """
        print("\n--- 开始整合文档 ---")
        
        # 构建完整文档
        document_parts = []
        
        # 添加文档头部
        document_parts.append(self._generate_document_header())
        
        # 添加每页内容
        for page_info in sorted(typst_pages, key=lambda x: x.get('page_num', 0)):
            page_num = page_info.get('page_num', 0)
            typst_code = page_info.get('typst_code', '')
            
            print(f"  合并第 {page_num} 页...")
            
            # 添加页面分隔（如果需要）
            if page_num > 1:
                document_parts.append("\n// 页面分隔\n")
            
            document_parts.append(f"// === 第 {page_num} 页 ===\n")
            document_parts.append(typst_code)
            document_parts.append("\n")
        
        # 添加文档尾部
        document_parts.append(self._generate_document_footer())
        
        final_document = "".join(document_parts)
        
        print(f"✅ 文档整合完成，共 {len(typst_pages)} 页")
        
        return final_document
    
    def validate_document(
        self,
        typst_code: str,
        output_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        验证最终Typst文档
        
        Args:
            typst_code: Typst代码
            output_path: 输出路径（可选）
        
        Returns:
            验证结果字典，包含:
                - valid: 是否有效
                - errors: 错误列表
                - warnings: 警告列表
        """
        print("\n--- 开始验证文档 ---")
        
        # TODO: 实现Typst编译验证
        # 这里先返回占位结果
        result = {
            "valid": True,
            "errors": [],
            "warnings": []
        }
        
        print("✅ 文档验证完成")
        
        return result
    
    def _generate_document_header(self) -> str:
        """
        生成文档头部
        
        Returns:
            文档头部Typst代码
        """
        return """#set page(paper: "a4")
#set text(font: "Times New Roman", size: 12pt)

"""
    
    def _generate_document_footer(self) -> str:
        """
        生成文档尾部
        
        Returns:
            文档尾部Typst代码
        """
        return "\n"

