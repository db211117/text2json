import streamlit as st
import os
import json
import sqlite3
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI
st.title("文本智能提取工具")
st.write("输入一段文本,AI 将自动提取情绪、紧急度和总结。")
load_dotenv()
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"), 
    base_url=os.getenv("BASE_URL")
)
user_input = st.text_area("请输入要分析的文本:", height=150)
st.write(f"当前输入了 {len(user_input)} 个字")
uploaded_file = st.file_uploader("选择你的CSV文件", type=["csv"])
if st.button("开始分析"):
    if user_input == "":
        st.warning("请先输入文本哦！")
    else:
        with st.spinner("AI 正在思考中..."):
            prompt = f"""
            请分析下面这段文本,并严格按JSON格式输出。
            只能输出JSON,不要输出任何其他解释文字。
            JSON必须包括以下字段:
            - "sentiment": 情绪(positive,neutral,negative)
            - "urgency": 紧急程度(high,medium,low)
            - "summary": 一句话总结
            文本内容：{user_input}
            """
            try:
                resp = client.chat.completions.create(
                    model="deepseek-chat", 
                    messages=[{"role": "user", "content": prompt}], 
                    temperature=0
                )
                data = json.loads(resp.choices[0].message.content)
                st.success("分析完成！")
                st.write(f"**情绪：** {data['sentiment']} | **紧急度：** {data['urgency']}")
                st.write(f"**总结：** {data['summary']}")
            except Exception as e:
                st.error(f"分析失败：{e}")
if uploaded_file is not None:
    try:
        df_upload = pd.read_csv(uploaded_file, encoding='gbk')
    except Exception:
        uploaded_file.seek(0)
        try:
            df_upload = pd.read_csv(uploaded_file, encoding='utf-8')
        except Exception as e:
            st.error(f"读取文件失败：请确保你上传的是标准格式的 CSV 文件。({e})")
            st.stop()
    if 'input_text' not in df_upload.columns:
        st.error("错误：你上传的表格里没有 'input_text' 这一列，请检查表头！")
    else:
        st.write(f"成功读取文件，共 {len(df_upload)} 条数据。")
        
        # 批量分析的按钮
        if st.button("开始批量分析"):
            results_list = []
            progress_bar = st.progress(0)
            
            for index, row in df_upload.iterrows():
                text = row['input_text']
                prompt_batch = f"""
                请分析下面这段文本,并严格按JSON格式输出。
                只能输出JSON,不要输出任何其他解释文字。
                JSON必须包括以下字段:
                - "sentiment": 情绪(positive,neutral,negative)
                - "urgency": 紧急程度(high,medium,low)
                - "summary": 一句话总结
                文本内容：{text}
                """
                try:
                    resp = client.chat.completions.create(
                        model="deepseek-chat", 
                        messages=[{"role": "user", "content": prompt_batch}], 
                        temperature=0
                    )
                    data = json.loads(resp.choices[0].message.content)
                    data['input_text'] = text 
                    results_list.append(data)
                except Exception as e:
                    st.error(f"处理第 {index+1} 条时出错：{e}")
                
                progress_bar.progress((index + 1) / len(df_upload))
                
            st.success("批量分析完成！")
            df_results = pd.DataFrame(results_list)
            df_results = df_results[['input_text', 'sentiment', 'urgency', 'summary']] # 调整列顺序
            st.dataframe(df_results)
            st.subheader("情绪分布图")
            sentiment_counts = df_results['sentiment'].value_counts()
            st.bar_chart(sentiment_counts)
            csv = df_results.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="下载分析结果 (CSV)",
                data=csv,
                file_name='ai_analysis_results.csv',
                mime='text/csv',
            )
st.sidebar.header("历史分析记录")
import os 
if os.path.exists("db/results.db"):
    conn = sqlite3.connect("db/results.db")
    df_history = pd.read_sql_query("SELECT * FROM results", conn)
    conn.close()
    st.sidebar.dataframe(df_history)
