#!/usr/bin/env python3
"""
Tesseract OCR修复脚本
"""

import os
import sys
import platform

def fix_tesseract():
    print("=== Tesseract OCR 配置修复 ===")

    system = platform.system()
    print(f"检测到操作系统: {system}")

    if system == "Windows":
        return fix_tesseract_windows()
    elif system == "Darwin":  # macOS
        return fix_tesseract_macos()
    elif system == "Linux":
        return fix_tesseract_linux()
    else:
        print(f"不支持的操作系统: {system}")
        return False

def fix_tesseract_windows():
    """修复Windows下的Tesseract配置"""
    print("修复Windows Tesseract配置...")

    # 可能的Tesseract安装路径
    possible_paths = [
        r'C:\Program Files\Tesseract-OCR',
        r'C:\Program Files (x86)\Tesseract-OCR',
        r'C:\Tesseract-OCR',
    ]

    tesseract_cmd = None
    tessdata_dir = None

    # 查找Tesseract安装路径
    for path in possible_paths:
        tesseract_exe = os.path.join(path, 'tesseract.exe')
        tessdata_path = os.path.join(path, 'tessdata')

        if os.path.exists(tesseract_exe):
            tesseract_cmd = tesseract_exe
            print(f"找到Tesseract可执行文件: {tesseract_exe}")

        if os.path.exists(tessdata_path):
            tessdata_dir = tessdata_path
            print(f"找到语言数据目录: {tessdata_path}")

            # 检查语言文件
            eng_file = os.path.join(tessdata_path, 'eng.traineddata')
            chi_file = os.path.join(tessdata_path, 'chi_sim.traineddata')

            if os.path.exists(eng_file):
                print("[OK] 英文语言包存在")
            else:
                print("[MISSING] 英文语言包缺失")

            if os.path.exists(chi_file):
                print("[OK] 中文语言包存在")
            else:
                print("[MISSING] 中文语言包缺失")

    if not tesseract_cmd:
        print("[ERROR] 未找到Tesseract可执行文件")
        print("请从 https://github.com/UB-Mannheim/tesseract/wiki 下载并安装")
        return False

    if not tessdata_dir:
        print("[ERROR] 未找到语言数据目录")
        print("请确保安装时选择了语言包")
        return False

    # 创建配置脚本
    config_content = f'''# Tesseract OCR 配置
import os
os.environ['TESSDATA_PREFIX'] = r'{tessdata_dir}'

import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'{tesseract_cmd}'

# 测试配置
try:
    version = pytesseract.get_tesseract_version()
    print(f"Tesseract版本: {{version}}")
    print("[OK] 配置成功")
except Exception as e:
    print(f"[ERROR] 配置失败: {{e}}")
'''

    with open('tesseract_config.py', 'w', encoding='utf-8') as f:
        f.write(config_content)

    print("已创建配置文件: tesseract_config.py")
    print("请在主程序中添加: import tesseract_config")

    return True

def fix_tesseract_macos():
    """修复macOS下的Tesseract配置"""
    print("macOS Tesseract配置检查...")

    # 检查Homebrew安装
    try:
        import subprocess
        result = subprocess.run(['brew', 'list', 'tesseract'],
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("[OK] Tesseract已通过Homebrew安装")
        else:
            print("请运行: brew install tesseract tesseract-lang")
            return False
    except:
        print("请先安装Homebrew: https://brew.sh/")
        return False

    return True

def fix_tesseract_linux():
    """修复Linux下的Tesseract配置"""
    print("Linux Tesseract配置检查...")

    try:
        import subprocess
        result = subprocess.run(['which', 'tesseract'],
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("[OK] Tesseract已安装")
        else:
            print("请运行: sudo apt install tesseract-ocr tesseract-ocr-chi-sim")
            return False
    except:
        print("无法检查tesseract安装状态")
        return False

    return True

def test_configuration():
    """测试Tesseract配置"""
    print("\n测试Tesseract配置...")

    try:
        import pytesseract
        from PIL import Image, ImageDraw

        # 创建测试图片
        img = Image.new('RGB', (200, 100), color='white')
        draw = ImageDraw.Draw(img)
        draw.text((10, 10), 'Test', fill='black')
        img.save('test.png')

        # 测试OCR
        text = pytesseract.image_to_string('test.png', lang='eng')
        os.remove('test.png')

        if text.strip():
            print("[OK] OCR功能正常")
            return True
        else:
            print("[ERROR] OCR无法识别文字")
            return False

    except Exception as e:
        print(f"[ERROR] OCR测试失败: {e}")
        return False

if __name__ == "__main__":
    success = fix_tesseract()
    if success:
        test_configuration()
    else:
        print("请根据上述提示修复Tesseract配置")