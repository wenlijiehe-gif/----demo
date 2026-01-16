# 智能发票/文档归档助手

一个基于OCR和AI的智能文档处理工具，能够自动识别图片中的发票和文档，提取关键信息并归档到Excel。

## 功能特性

- 🖼️ **图片上传**: 支持多种图片格式（PNG、JPG、JPEG、BMP、TIFF）
- 🔍 **OCR文字提取**: 使用Tesseract OCR引擎提取图片中的文字
- 🤖 **AI智能分析**: 集成DeepSeek API进行文档分类和信息提取
- 📊 **自动归档**: 将处理结果保存到Excel文件中
- 💾 **历史记录**: 查看和下载所有处理过的文档记录

## 安装步骤

### 1. 克隆项目
```bash
git clone <repository-url>
cd invoice-assistant
```

### 2. 安装Python依赖
```bash
pip install -r requirements.txt
```

### 3. 安装Tesseract OCR
**Windows:**
- 下载安装包：https://github.com/UB-Mannheim/tesseract/wiki
- 安装时选择中文语言包
- 记录安装路径（通常是 `C:\Program Files\Tesseract-OCR\`）

**macOS:**
```bash
brew install tesseract tesseract-lang
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install tesseract-ocr tesseract-ocr-chi-sim
```

### 4. 配置API密钥
1. 复制环境变量模板：
```bash
cp env_example.txt .env
```

2. 编辑 `.env` 文件，添加你的DeepSeek API密钥：
```
DEEPSEEK_API_KEY=your_actual_api_key_here
```

3. 从 [DeepSeek平台](https://platform.deepseek.com/) 获取API密钥

### 5. 配置Tesseract路径（Windows）
如果Tesseract不在默认路径，在 `invoice_assistant.py` 文件开头取消注释并修改路径：
```python
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

## 使用方法

### 启动应用
```bash
streamlit run invoice_assistant.py
```

### 操作步骤
1. **上传图片**: 点击文件上传区域，选择要处理的发票或文档图片
2. **开始处理**: 点击"开始处理"按钮，系统将：
   - 使用OCR提取图片中的文字
   - 调用AI分析提取关键信息（类型、日期、金额等）
   - 自动保存到Excel文件
3. **查看结果**: 处理完成后可查看提取的信息和Excel预览
4. **下载文件**: 可下载完整的Excel归档文件

## 支持的文档类型

- 发票（增值税发票、普通发票等）
- 收据
- 合同
- 其他财务文档

## 提取的信息

- 文档类型
- 日期
- 金额
- 公司名称
- 发票号码
- 处理时间戳
- 原始OCR文本

## 项目结构

```
invoice-assistant/
├── invoice_assistant.py    # 主程序文件
├── requirements.txt        # Python依赖
├── env_example.txt         # 环境变量模板
├── README.md              # 说明文档
└── invoice_archive.xlsx   # 生成的Excel文件（运行后创建）
```

## 注意事项

1. **图片质量**: 为获得更好的OCR效果，请使用清晰、无扭曲的图片
2. **文字方向**: 确保文档中的文字方向正确
3. **API额度**: 注意DeepSeek API的使用额度
4. **数据安全**: 敏感文档请谨慎上传

## 故障排除

### OCR识别效果不佳
- 检查图片分辨率和清晰度
- 确保文字与背景对比度足够
- 尝试调整图片角度

### API调用失败
- 检查API密钥是否正确
- 确认网络连接正常
- 查看API账户余额

### Tesseract未找到
- 确认Tesseract已正确安装
- 检查路径配置是否正确
- 重启Python环境

## 技术栈

- **前端界面**: Streamlit
- **OCR引擎**: Tesseract
- **AI模型**: DeepSeek API
- **数据存储**: Excel (openpyxl)
- **图像处理**: Pillow

## 许可证

MIT License