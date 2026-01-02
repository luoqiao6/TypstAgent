#!/usr/bin/env python3
"""
测试前检查脚本
验证是否准备好运行测试
"""
import sys
import os
from pathlib import Path


def check_python_version():
    """检查Python版本"""
    print("1. 检查Python版本...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print(f"   ✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"   ❌ Python版本过低: {version.major}.{version.minor}.{version.micro}")
        print("   需要Python 3.10或更高版本")
        return False


def check_dependencies():
    """检查依赖"""
    print("\n2. 检查依赖...")
    required = ['pytest', 'openai', 'python-dotenv']
    missing = []
    
    for dep in required:
        try:
            __import__(dep.replace('-', '_'))
            print(f"   ✅ {dep}")
        except ImportError:
            print(f"   ❌ {dep} 未安装")
            missing.append(dep)
    
    if missing:
        print(f"\n   请运行: pip install {' '.join(missing)}")
        return False
    return True


def check_project_structure():
    """检查项目结构"""
    print("\n3. 检查项目结构...")
    required_dirs = ['src', 'tests']
    required_files = ['pytest.ini', 'requirements.txt']
    all_ok = True
    
    for dir_name in required_dirs:
        if Path(dir_name).exists():
            print(f"   ✅ {dir_name}/")
        else:
            print(f"   ❌ {dir_name}/ 不存在")
            all_ok = False
    
    for file_name in required_files:
        if Path(file_name).exists():
            print(f"   ✅ {file_name}")
        else:
            print(f"   ❌ {file_name} 不存在")
            all_ok = False
    
    return all_ok


def check_imports():
    """检查导入"""
    print("\n4. 检查模块导入...")
    modules = [
        'src.core.llm_client',
        'src.core.tool_executor',
        'src.layers.planner',
        'src.tools.base',
    ]
    
    all_ok = True
    for module in modules:
        try:
            __import__(module)
            print(f"   ✅ {module}")
        except ImportError as e:
            print(f"   ❌ {module}: {e}")
            all_ok = False
    
    return all_ok


def check_test_files():
    """检查测试文件"""
    print("\n5. 检查测试文件...")
    test_files = [
        'tests/__init__.py',
        'tests/conftest.py',
        'tests/unit/test_llm_client.py',
        'tests/unit/test_tool_executor.py',
    ]
    
    all_ok = True
    for test_file in test_files:
        if Path(test_file).exists():
            print(f"   ✅ {test_file}")
        else:
            print(f"   ❌ {test_file} 不存在")
            all_ok = False
    
    return all_ok


def check_env_vars():
    """检查环境变量（可选）"""
    print("\n6. 检查环境变量（可选）...")
    env_vars = ['LLM_MODEL_ID', 'LLM_API_KEY', 'LLM_BASE_URL']
    has_env = False
    
    for var in env_vars:
        if os.getenv(var):
            print(f"   ✅ {var} 已设置")
            has_env = True
        else:
            print(f"   ⚠️  {var} 未设置（测试使用Mock，不需要）")
    
    if not has_env:
        print("   ℹ️  测试使用Mock对象，不需要真实API密钥")
    
    return True  # 环境变量是可选的


def main():
    """主函数"""
    print("=" * 60)
    print("TypstAgent 测试前检查")
    print("=" * 60)
    
    checks = [
        ("Python版本", check_python_version),
        ("依赖", check_dependencies),
        ("项目结构", check_project_structure),
        ("模块导入", check_imports),
        ("测试文件", check_test_files),
        ("环境变量", check_env_vars),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"   ❌ 检查失败: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("检查结果汇总")
    print("=" * 60)
    
    all_passed = True
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name}: {status}")
        if not result:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ 所有检查通过！可以运行测试了。")
        print("\n运行测试:")
        print("  pytest                    # 运行所有测试")
        print("  pytest tests/unit/ -v     # 运行单元测试")
        print("  pytest tests/integration/ # 运行集成测试")
        return 0
    else:
        print("❌ 部分检查失败，请先解决问题。")
        print("\n建议:")
        print("  1. 安装依赖: pip install -r requirements.txt")
        print("  2. 安装为开发包: pip install -e .")
        print("  3. 查看: tests/运行测试指南.md")
        return 1


if __name__ == "__main__":
    sys.exit(main())

