import streamlit as st
import pytesseract
from PIL import Image
import pandas as pd
import requests
import json
import os
from datetime import datetime
import tempfile
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置Tesseract路径和数据目录（Windows环境下需要）
# 如果修复脚本生成了tesseract_config.py，请取消下面的注释
# import tesseract_config

class InvoiceAssistant:
    def __init__(self):
        self.deepseek_api_key = os.getenv('DEEPSEEK_API_KEY')
        self.deepseek_base_url = "https://api.deepseek.com/v1/chat/completions"
        self.excel_file = "invoice_archive.xlsx"

        # 初始化Excel文件
        self._init_excel()

    def _init_excel(self):
        """初始化Excel文件"""
        if not os.path.exists(self.excel_file):
            df = pd.DataFrame(columns=[
                '文件名', '文档类型', '日期', '金额', '公司名称',
                '发票号码', '识别时间', '原始文本'
            ])
            df.to_excel(self.excel_file, index=False)

    def extract_text_from_image(self, image_file):
        """使用OCR从图片中提取文字"""
        try:
            image = Image.open(image_file)

            # OCR配置
            custom_config = r'--oem 3 --psm 6 -l chi_sim+eng'

            # 提取文字
            text = pytesseract.image_to_string(image, config=custom_config, lang='chi_sim+eng')

            return text.strip()
        except Exception as e:
            st.error(f"OCR处理失败: {str(e)}")
            return ""

    def classify_and_extract_info(self, text):
        """使用DeepSeek API分类文档并提取关键信息"""
        if not self.deepseek_api_key:
            return {
                'document_type': '未知',
                'date': '',
                'amount': '',
                'company_name': '',
                'invoice_number': ''
            }

        prompt = f"""
请分析以下文本，这是一张发票或文档的OCR识别结果。
请提取以下关键信息：
1. 文档类型（发票、收据、合同等）
2. 日期
3. 金额（数字格式）
4. 公司名称
5. 发票号码（如有）

请以JSON格式返回，格式如下：
{{
    "document_type": "发票",
    "date": "2024-01-15",
    "amount": "150.00",
    "company_name": "某某公司",
    "invoice_number": "INV20240001"
}}

文本内容：
{text}
"""

        try:
            headers = {
                "Authorization": f"Bearer {self.deepseek_api_key}",
                "Content-Type": "application/json"
            }

            data = {
                "model": "deepseek-chat",
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.1,
                "max_tokens": 1000
            }

            response = requests.post(self.deepseek_base_url, headers=headers, json=data)
            response.raise_for_status()

            result = response.json()
            content = result['choices'][0]['message']['content']

            # 尝试解析JSON响应
            try:
                info = json.loads(content)
                return info
            except json.JSONDecodeError:
                # 如果JSON解析失败，手动提取信息
                return self._parse_response_manually(content)

        except Exception as e:
            st.error(f"API调用失败: {str(e)}")
            return {
                'document_type': '未知',
                'date': '',
                'amount': '',
                'company_name': '',
                'invoice_number': ''
            }

    def _parse_response_manually(self, content):
        """手动解析API响应"""
        info = {
            'document_type': '未知',
            'date': '',
            'amount': '',
            'company_name': '',
            'invoice_number': ''
        }

        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            if '文档类型' in line or '类型' in line:
                info['document_type'] = line.split('：')[-1].strip() if '：' in line else line
            elif '日期' in line:
                info['date'] = line.split('：')[-1].strip() if '：' in line else line
            elif '金额' in line:
                info['amount'] = line.split('：')[-1].strip() if '：' in line else line
            elif '公司' in line:
                info['company_name'] = line.split('：')[-1].strip() if '：' in line else line
            elif '发票号' in line or '号码' in line:
                info['invoice_number'] = line.split('：')[-1].strip() if '：' in line else line

        return info

    def save_to_excel(self, filename, extracted_info, raw_text):
        """将结果保存到Excel文件"""
        try:
            # 读取现有数据
            df = pd.read_excel(self.excel_file)

            # 创建新记录
            new_record = {
                '文件名': filename,
                '文档类型': extracted_info.get('document_type', ''),
                '日期': extracted_info.get('date', ''),
                '金额': extracted_info.get('amount', ''),
                '公司名称': extracted_info.get('company_name', ''),
                '发票号码': extracted_info.get('invoice_number', ''),
                '识别时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                '原始文本': raw_text[:500]  # 限制文本长度
            }

            # 添加到DataFrame
            df = pd.concat([df, pd.DataFrame([new_record])], ignore_index=True)

            # 保存到Excel
            df.to_excel(self.excel_file, index=False)

            return True
        except Exception as e:
            st.error(f"保存到Excel失败: {str(e)}")
            return False

def main():
    st.set_page_config(
        page_title="智能发票/文档归档助手",
        page_icon="📄",
        layout="wide"
    )

    st.title("智能发票/文档归档助手")
    st.markdown("上传图片，自动提取文字并归档到Excel")

    # 初始化助手
    assistant = InvoiceAssistant()

    # 检查API密钥
    if not assistant.deepseek_api_key:
        st.warning("请在.env文件中设置DEEPSEEK_API_KEY环境变量")
        st.code("""
# 创建 .env 文件并添加：
DEEPSEEK_API_KEY=your_api_key_here
        """)
        return

    # 文件上传
    uploaded_file = st.file_uploader(
        "选择要处理的图片文件",
        type=['png', 'jpg', 'jpeg', 'bmp', 'tiff'],
        help="支持PNG、JPG、JPEG、BMP、TIFF格式的图片"
    )

    if uploaded_file is not None:
        # 显示上传的图片
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("上传的图片")
            st.image(uploaded_file, use_column_width=True)

        with col2:
            st.subheader("处理结果")

            if st.button("开始处理", type="primary"):
                with st.spinner("正在处理图片..."):
                    # OCR提取文字
                    text = assistant.extract_text_from_image(uploaded_file)

                    if text:
                        st.success("OCR文字提取完成")
                        with st.expander("查看提取的文字"):
                            st.text_area("OCR结果", text, height=200)

                        # AI分析
                        with st.spinner("正在AI分析..."):
                            extracted_info = assistant.classify_and_extract_info(text)

                        # 显示提取的信息
                        st.subheader("提取的关键信息")
                        info_col1, info_col2 = st.columns(2)

                        with info_col1:
                            st.write(f"**文档类型:** {extracted_info.get('document_type', '未知')}")
                            st.write(f"**日期:** {extracted_info.get('date', '')}")
                            st.write(f"**金额:** {extracted_info.get('amount', '')}")

                        with info_col2:
                            st.write(f"**公司名称:** {extracted_info.get('company_name', '')}")
                            st.write(f"**发票号码:** {extracted_info.get('invoice_number', '')}")

                        # 保存到Excel
                        if assistant.save_to_excel(
                            uploaded_file.name,
                            extracted_info,
                            text
                        ):
                            st.success("已保存到Excel文件")

                            # 显示Excel预览
                            df = pd.read_excel(assistant.excel_file)
                            st.subheader("Excel文件预览")
                            st.dataframe(df.tail(5), use_container_width=True)
                        else:
                            st.error("保存失败")
                    else:
                        st.error("未能提取到文字，请检查图片质量")

    # 显示历史记录
    st.markdown("---")
    st.subheader("历史记录")

    if os.path.exists(assistant.excel_file):
        df = pd.read_excel(assistant.excel_file)
        if len(df) > 0:
            st.dataframe(df, use_container_width=True)

            # 下载按钮
            with open(assistant.excel_file, "rb") as file:
                st.download_button(
                    label="下载Excel文件",
                    data=file,
                    file_name="invoice_archive.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
        else:
            st.info("暂无记录")
    else:
        st.info("暂无记录")

if __name__ == "__main__":
    main()