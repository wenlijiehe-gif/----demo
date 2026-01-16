#!/usr/bin/env python3
"""
智能发票/文档归档助手 - 启动脚本
"""

import os
import sys
import subprocess

def check_requirements():
    """检查必要的依赖"""
    try:
        import streamlit
        import pytesseract
        from PIL import Image
        import pandas
        import requests
        import dotenv
        print("所有Python依赖已安装")
        return True
    except ImportError as e:
        print(f"缺少依赖: {e}")
        print("请运行: pip install -r requirements.txt")
        return False

def check_tesseract():
    """检查Tesseract OCR是否安装"""
    try:
        import pytesseract
        # 尝试获取版本信息
        version = pytesseract.get_tesseract_version()
        print(f"Tesseract OCR已安装 (版本: {version})")
        return True
    except Exception as e:
        print(f"Tesseract OCR未找到: {e}")
        print("请安装Tesseract OCR:")
        print("- Windows: https://github.com/UB-Mannheim/tesseract/wiki")
        print("- macOS: brew install tesseract tesseract-lang")
        print("- Ubuntu: sudo apt install tesseract-ocr tesseract-ocr-chi-sim")
        return False

def check_env_file():
    """检查环境变量文件"""
    if not os.path.exists('.env'):
        print("未找到.env文件")
        if os.path.exists('env_example.txt'):
            print("请复制 env_example.txt 为 .env 并配置API密钥")
        else:
            print("请创建.env文件并添加DEEPSEEK_API_KEY")
        return False

    # 检查API密钥
    from dotenv import load_dotenv
    load_dotenv()
    api_key = os.getenv('DEEPSEEK_API_KEY')
    if not api_key or api_key == 'your_deepseek_api_key_here':
        print("请在.env文件中设置正确的DEEPSEEK_API_KEY")
        return False

    print("环境变量配置正确")
    return True

def main():
    """主函数"""
    print("=== 智能发票/文档归档助手 ===")

    # 检查依赖
    if not check_requirements():
        return

    # 检查Tesseract
    if not check_tesseract():
        return

    # 检查环境变量
    if not check_env_file():
        return

    print("\n正在启动应用...")

    # 启动Streamlit应用
    # 启动Streamlit应用
    try:
        # --- 修改开始 ---
        cmd = [
            sys.executable, "-m", "streamlit", "run", "invoice_assistant.py",
            "--server.address=0.0.0.0",  # 允许外部访问 (关键!)
            "--server.port=8501"       # 指定端口 (可选，默认就是8501)
        ]
        # --- 修改结束 ---
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n应用已停止")
    except Exception as e:
        print(f"启动失败: {e}")

if __name__ == "__main__":
    main()