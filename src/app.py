import streamlit as st
import os
import json
import sqlite3
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI
st.set_page_config(page_title="批量文本智能分析",page_icon="📕")
conn=sqlite3.connect("db/results.db")
cursor=conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS results(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        input_text TEXT,
        sentiment TEXT,
        urgency TEXT,
        summary TEXT
    )
''')
conn.commit()
st.title("批量文本智能分析工具")
st.info("在这里,你可以输入单条文本进行分析,也可以上传包含'input_text'列的CSV文件进行批量处理.")
load_dotenv()
client=OpenAI(api_key=os.getenv("OPENAI_API_KEY"),base_url=os.getenv("BASE_URL"))
col_input,col_result=st.columns([1,2])
with col_input:
    st.subheader("输入区")
    tab1,tab2=st.tabs(["🚀单条分析","批量分析"])
    with tab1:
        task=st.selectbox("请选择AI要执行的任务:",["情绪分析","中英互译","提取关键词"])
        temp=st.slider("AI脑洞大小(Temperature):",min_value=0.0,max_value=1.0,value=0.0,step=0.1)
        user_input=st.text_area("请输入一段文本：",height=150)
        if st.button("开始单条分析 🚀"):
            if user_input == "":
                st.warning("请先输入文本哦！")
            else:
                with col_result:
                    st.subheader("🎯 单条分析结果")
                    with st.spinner("AI 正在思考中..."):
                        if task=="情绪分析":
                            prompt=f"请分析这段话的情绪(positive/neutral/negarive)和总结,请必须用JSON格式输出,包含sentment和summary字段。文本:{user_input}"
                        elif task=="中英互译":
                            prompt =f"请将下面这段话进行中英互译(如果中文就翻译成英文,英文就翻译成中文).请必须用JSON格式输出,包含translation字段.文本:{user_input}"
                        else :
                            prompt=f"请提取这段话里的三个核心关键词.请必须用JSON格式输出,包含keywords字段(列表形式).文本:{user_input}"
                        try:
                            resp = client.chat.completions.create(
                                model="deepseek-chat",
                                messages=[{"role": "user", "content": prompt}],
                                response_format={"type": "json_object"},
                                temperature=temp
                            )
                            data = json.loads(resp.choices[0].message.content)
                            if task == "情绪分析":
                                cursor.execute('''
                                    INSERT INTO results (input_text, sentiment, urgency, summary) 
                                    VALUES (?, ?, ?, ?)
                                ''', (user_input, data.get('sentiment', '无'), data.get('urgency', '无'), data.get('summary', '')))
                                conn.commit()
                                st.toast("数据已成功保存！", icon="🎉")
                            if task=="情绪分析":
                                c1, c2 = st.columns(2)
                                c1.metric("识别情绪", data.get('sentiment','无'))
                                st.markdown(f"**📝 一句话总结：** {data.get('summary','')}")    
                            elif task=="中英互译":
                                st.markdown(f"**翻译结果:**\n\n{data.get('translation','')}")
                            else:
                                st.markdown(f"**关键词:**{data.get('keywords',[])}")                    
                        except Exception as e:
                            st.error(f"出错了：{e}")
with tab2:
    uploaded_file=st.file_uploader("选择CSV文件",type=["csv"])
    if uploaded_file is not None:
        try:
            df_upload = pd.read_csv(uploaded_file, encoding='gbk')
        except Exception:
            uploaded_file.seek(0)
            try:
                df_upload = pd.read_csv(uploaded_file, encoding='utf-8')
            except Exception as e:
                st.error(f"❌ 读取文件失败：请确保上传标准 CSV。({e})")
                st.stop()
        if 'input_text'not in df_upload.columns:
            st.error("错误:表格里没有'input_text'这一列!")
        else:
            st.success(f"成功读取文件，共 {len(df_upload)} 条数据。")            
            if st.button("开始批量分析 "):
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
                        cursor.execute('''
                            INSERT INTO results (input_text, sentiment, urgency, summary) 
                            VALUES (?, ?, ?, ?)
                            ''', (text, data['sentiment'], data['urgency'], data['summary']))
                        conn.commit()
                    except Exception as e:
                        st.error(f"处理第 {index+1} 条时出错：{e}")
                    progress_bar.progress((index + 1) / len(df_upload)) 
                st.success("批量分析完成！")
                with col_result:
                    df_results = pd.DataFrame(results_list)
                    df_results = df_results[['input_text', 'sentiment', 'urgency', 'summary']]
                    st.dataframe(df_results,use_container_width=True)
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
try:
    conn=sqlite3.connect("db/results.db")
    df_history=pd.read_sql_query("SELECT *FROM results ORDER BY id DESC LIMIT 5",conn)
    st.sidebar.dataframe(df_history,use_container_width=True)
except Exception as e:
    st.sidebar.write("暂无历史记录")
