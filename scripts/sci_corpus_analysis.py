import streamlit as st
from sci_paper_assistant import extract_docx_data, analyze_corpus_text, detect_sensitive_info
import os


def main():
    st.title("SCI 语料分析工具")
    st.header("上传 Word 语料，分析发表差距与敏感数据")

    uploaded_file = st.file_uploader("上传DOCX文件（语料）", type="docx")
    if uploaded_file is not None:
        with open("temp.docx", "wb") as f:
            f.write(uploaded_file.getvalue())
        extracted_data = extract_docx_data("temp.docx")
        os.remove("temp.docx")

        st.subheader("提取内容")
        st.text_area("提取的文本", extracted_data, height=300)

        if st.button("开始分析"):
            analysis = analyze_corpus_text(extracted_data)
            sensitive = detect_sensitive_info(extracted_data)

            st.subheader("SCI发表差距分析")
            st.markdown(f"**研究类型判断：** {analysis['study_type']}")
            st.markdown(f"**当前就绪度：** {analysis['readiness']}")
            if analysis['gaps']:
                st.markdown("**主要差距:**")
                for gap in analysis['gaps']:
                    st.write(f"- {gap}")
            if analysis['notes']:
                st.markdown("**补充说明:**")
                for note in analysis['notes']:
                    st.write(f"- {note}")

            st.subheader("敏感数据检测")
            if sensitive:
                st.warning("检测到可能的敏感信息，请进一步核查：")
                for item in sensitive:
                    st.write(f"- {item}")
            else:
                st.success("未检测到明显敏感信息。请在提交前自行进一步核验。")

            report = f"研究类型判断: {analysis['study_type']}\n就绪度: {analysis['readiness']}\n\n"
            if analysis['gaps']:
                report += "主要差距:\n"
                report += '\n'.join([f"- {gap}" for gap in analysis['gaps']]) + '\n\n'
            if analysis['notes']:
                report += "补充说明:\n"
                report += '\n'.join([f"- {note}" for note in analysis['notes']]) + '\n\n'
            if sensitive:
                report += "敏感数据检测:\n"
                report += '\n'.join([f"- {item}" for item in sensitive]) + '\n\n'
            else:
                report += "敏感数据检测: 未检测到明显敏感信息。\n\n"
            report += "原始语料:\n" + extracted_data
            st.download_button("下载分析报告", report, file_name="corpus_analysis_report.md")


if __name__ == "__main__":
    main()
