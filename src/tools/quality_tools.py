"""
质量评估工具
提供图片对比、相似度计算等功能
"""
import os
from typing import Dict, Any, Optional
from pathlib import Path

from .base import BaseTool, ToolResult

# 尝试导入图像处理库
try:
    from PIL import Image
    import numpy as np
    IMAGE_LIBS_AVAILABLE = True
except ImportError:
    IMAGE_LIBS_AVAILABLE = False
    print("⚠️ 警告: PIL/numpy未安装，图片对比功能将不可用")


class CompareImagesTool(BaseTool):
    """
    图片对比工具
    对比两张图片的相似度
    """
    
    def __init__(self):
        super().__init__(
            name="CompareImages",
            description="对比两张图片的相似度。输入: 原图片路径、生成图片路径"
        )
    
    def validate_input(self, original_path: str, generated_path: str, *args, **kwargs) -> tuple[bool, Optional[str]]:
        """验证输入参数"""
        if not IMAGE_LIBS_AVAILABLE:
            return False, "图像处理库未安装"
        
        if not os.path.exists(original_path):
            return False, f"原图片不存在: {original_path}"
        
        if not os.path.exists(generated_path):
            return False, f"生成图片不存在: {generated_path}"
        
        return True, None
    
    def execute(self, original_path: str, generated_path: str, *args, **kwargs) -> ToolResult:
        """
        对比两张图片
        
        Args:
            original_path: 原图片路径
            generated_path: 生成图片路径
        
        Returns:
            ToolResult: 包含相似度信息的ToolResult
        """
        is_valid, error = self.validate_input(original_path, generated_path)
        if not is_valid:
            return ToolResult(success=False, error=error)
        
        try:
            # 加载图片
            img1 = Image.open(original_path).convert('RGB')
            img2 = Image.open(generated_path).convert('RGB')
            
            # 调整大小使其一致
            if img1.size != img2.size:
                img2 = img2.resize(img1.size, Image.Resampling.LANCZOS)
            
            # 转换为numpy数组
            arr1 = np.array(img1)
            arr2 = np.array(img2)
            
            # 计算相似度（使用简单的均方误差）
            mse = np.mean((arr1 - arr2) ** 2)
            max_pixel = 255.0
            similarity = 1 - (mse / (max_pixel ** 2))
            
            # 计算结构相似度（简化版）
            # 这里使用简单的像素差异比例
            diff = np.abs(arr1.astype(float) - arr2.astype(float))
            pixel_diff_ratio = np.mean(diff) / max_pixel
            
            return ToolResult(
                success=True,
                data={
                    'similarity': float(similarity),
                    'mse': float(mse),
                    'pixel_diff_ratio': float(pixel_diff_ratio),
                    'needs_improvement': similarity < 0.85
                },
                metadata={
                    'original_path': original_path,
                    'generated_path': generated_path
                }
            )
        
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"图片对比出错: {str(e)}"
            )


class QualityTools:
    """
    质量评估工具集合
    提供统一的工具访问接口
    """
    
    def __init__(self):
        """初始化质量评估工具集合"""
        self.compare_images_tool = CompareImagesTool()
    
    def get_all_tools(self) -> list:
        """
        获取所有工具
        
        Returns:
            工具列表
        """
        return [
            self.compare_images_tool,
        ]
    
    @staticmethod
    def is_available() -> bool:
        """
        检查质量评估工具是否可用
        
        Returns:
            是否可用
        """
        return IMAGE_LIBS_AVAILABLE

