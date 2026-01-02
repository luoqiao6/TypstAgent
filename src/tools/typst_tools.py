"""
Typst工具封装
提供Typst编译、语法检查等功能
"""
import os
import subprocess
import tempfile
from typing import Dict, Any, Optional
from pathlib import Path

from .base import BaseTool, ToolResult


class TypstCompileTool(BaseTool):
    """
    Typst编译工具
    编译Typst代码为PDF
    """
    
    def __init__(self):
        super().__init__(
            name="TypstCompile",
            description="编译Typst代码为PDF文件。输入: Typst代码、输出PDF路径（可选）"
        )
    
    def validate_input(self, typst_code: str, output_path: Optional[str] = None, *args, **kwargs) -> tuple[bool, Optional[str]]:
        """验证输入参数"""
        if not typst_code or not typst_code.strip():
            return False, "Typst代码不能为空"
        
        return True, None
    
    def execute(self, typst_code: str, output_path: Optional[str] = None, *args, **kwargs) -> ToolResult:
        """
        编译Typst代码
        
        Args:
            typst_code: Typst代码
            output_path: 输出PDF路径（可选）
        
        Returns:
            ToolResult: 包含编译结果的ToolResult
        """
        is_valid, error = self.validate_input(typst_code, output_path)
        if not is_valid:
            return ToolResult(success=False, error=error)
        
        try:
            # 创建临时Typst文件
            with tempfile.NamedTemporaryFile(mode='w', suffix='.typ', delete=False, encoding='utf-8') as f:
                f.write(typst_code)
                temp_typst_path = f.name
            
            # 如果没有指定输出路径，使用临时文件
            if output_path is None:
                output_path = temp_typst_path.replace('.typ', '.pdf')
            
            # 调用typst编译
            result = subprocess.run(
                ['typst', 'compile', temp_typst_path, output_path],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # 清理临时文件
            try:
                os.unlink(temp_typst_path)
            except:
                pass
            
            if result.returncode == 0:
                return ToolResult(
                    success=True,
                    data={
                        'pdf_path': output_path,
                        'message': '编译成功'
                    },
                    metadata={
                        'output_path': output_path
                    }
                )
            else:
                error_msg = result.stderr or result.stdout or "编译失败"
                return ToolResult(
                    success=False,
                    error=error_msg,
                    metadata={
                        'returncode': result.returncode
                    }
                )
        
        except FileNotFoundError:
            return ToolResult(
                success=False,
                error="Typst编译器未找到，请确保已安装typst CLI工具"
            )
        except subprocess.TimeoutExpired:
            return ToolResult(
                success=False,
                error="编译超时"
            )
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Typst编译出错: {str(e)}"
            )


class TypstValidateTool(BaseTool):
    """
    Typst语法验证工具
    检查Typst代码语法是否正确
    """
    
    def __init__(self):
        super().__init__(
            name="TypstValidate",
            description="验证Typst代码语法是否正确。输入: Typst代码"
        )
    
    def validate_input(self, typst_code: str, *args, **kwargs) -> tuple[bool, Optional[str]]:
        """验证输入参数"""
        if not typst_code or not typst_code.strip():
            return False, "Typst代码不能为空"
        
        return True, None
    
    def execute(self, typst_code: str, *args, **kwargs) -> ToolResult:
        """
        验证Typst代码语法
        
        Args:
            typst_code: Typst代码
        
        Returns:
            ToolResult: 包含验证结果的ToolResult
        """
        is_valid, error = self.validate_input(typst_code)
        if not is_valid:
            return ToolResult(success=False, error=error)
        
        try:
            # 创建临时Typst文件
            with tempfile.NamedTemporaryFile(mode='w', suffix='.typ', delete=False, encoding='utf-8') as f:
                f.write(typst_code)
                temp_typst_path = f.name
            
            temp_pdf_path = temp_typst_path.replace('.typ', '.pdf')
            
            # 尝试编译（不关心输出，只检查语法）
            result = subprocess.run(
                ['typst', 'compile', temp_typst_path, temp_pdf_path],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # 清理临时文件
            try:
                os.unlink(temp_typst_path)
                if os.path.exists(temp_pdf_path):
                    os.unlink(temp_pdf_path)
            except:
                pass
            
            if result.returncode == 0:
                return ToolResult(
                    success=True,
                    data={
                        'valid': True,
                        'errors': []
                    }
                )
            else:
                # 解析错误信息
                error_lines = []
                if result.stderr:
                    error_lines = [line.strip() for line in result.stderr.split('\n') if line.strip()]
                
                return ToolResult(
                    success=True,  # 验证本身成功，只是代码有错误
                    data={
                        'valid': False,
                        'errors': error_lines
                    },
                    metadata={
                        'returncode': result.returncode
                    }
                )
        
        except FileNotFoundError:
            return ToolResult(
                success=False,
                error="Typst编译器未找到，请确保已安装typst CLI工具"
            )
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Typst验证出错: {str(e)}"
            )


class TypstTools:
    """
    Typst工具集合
    提供统一的工具访问接口
    """
    
    def __init__(self):
        """初始化Typst工具集合"""
        self.compile_tool = TypstCompileTool()
        self.validate_tool = TypstValidateTool()
    
    def get_all_tools(self) -> list:
        """
        获取所有工具
        
        Returns:
            工具列表
        """
        return [
            self.compile_tool,
            self.validate_tool,
        ]
    
    @staticmethod
    def is_available() -> bool:
        """
        检查Typst是否可用
        
        Returns:
            是否可用
        """
        try:
            result = subprocess.run(
                ['typst', '--version'],
                capture_output=True,
                timeout=5
            )
            return result.returncode == 0
        except:
            return False

