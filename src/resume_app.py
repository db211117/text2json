import streamlit as st
import time
import ai_tools
import os
import json
import sqlite3
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI
st.set_page_config(page_title="AI简历一件解析工具",page_icon="📕")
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
st.title("AI批量简历解析工具")
st.info("在这里,你可以输入单条文本进行分析,也可以上传包含'input_text'列的CSV文件进行批量处理.")
load_dotenv()
client=OpenAI(api_key=os.getenv("OPENAI_API_KEY"),base_url=os.getenv("BASE_URL"))
col_input,col_result=st.columns([1,2])
with col_input:
    st.subheader("输入区")
    tab1,tab2=st.tabs(["🚀单条分析","批量分析"])
    with tab1:
        task="提取简历信息"
        temp=st.slider("AI脑洞大小(Temperature):",min_value=0.0,max_value=1.0,value=0.0,step=0.1)
        user_input=st.text_area("请输入一段文本：",height=150)
        if st.button("开始单条分析 🚀"):
            if user_input == "":
                st.warning("请先输入文本哦！")
            else:
                with col_result:
                    st.subheader("🎯 单条分析结果")
                    with st.spinner("AI 正在思考中..."):
                        prompt=f"""
                        请提取下面这段简历中的关键信息。
                        请必须用 json 格式输出，包含以下字段：
                        - "name": 姓名 (如果没有就填 "未知")
                        - "phone": 电话号码 (如果没有就填 "未知")
                        - "skills": 核心技能 (列表形式，比如 ["Python", "数据分析"])
                        - "experience": 工作经验年限 (只填数字，如果没有就填 0)
                        简历文本：{user_input}
                        """
                        data=ai_tools.ask_ai(prompt)
                        if"error"in data:
                            st.error(f"出错了:{data['error']}")
                        else:
                            st.success("简历解析完成")
                            c1, c2 = st.columns(2)
                            c1.metric("候选人姓名", data.get('name', '未知'))
                            c2.metric("工作年限", f"{data.get('experience', 0)} 年")
                            st.markdown(f"**联系电话：** {data.get('phone', '未知')}")
                            skills = data.get('skills', [])
                            st.markdown(f"**核心技能：**")
                            st.write(" ".join([f"`{s}`" for s in skills]))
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
                    请提取下面这段简历中的关键信息。
                    请必须用 json 格式输出，包含以下字段：
                    - "name": 姓名 (如果没有就填 "未知")
                    - "phone": 电话号码 (如果没有就填 "未知")
                    - "skills": 核心技能 (列表形式，比如 ["Python", "数据分析"])
                    - "experience": 工作经验年限 (只填数字，如果没有就填 0)
                    简历文本：{text}
                    """
                    data=ai_tools.ask_ai(prompt_batch)
                    if "error" in data:
                        st.error(f"处理第{index+1}条时出错:{data['error']}")
                    else:
                        data['input_text']=text
                        results_list.append(data)
                    progress_bar.progress((index + 1) / len(df_upload)) 
                st.success("简历批量分析完成！")
                st.balloons()
                with col_result:
                    if not results_list:
                        st.error("所有简历解析都失败了，请检查提示词或网络。")
                    else:
                        df_results = pd.DataFrame(results_list)
                        df_results = df_results[['input_text', 'name', 'phone', 'experience','skills']]
                        st.dataframe(df_results,use_container_width=True)
                        csv = df_results.to_csv(index=False).encode('utf-8')
                        current_time=time.strftime("%Y%m%d_%H%M")
                        st.download_button(
                            label="下载分析结果 (CSV)",
                            data=csv,
                            file_name=f'resume_analysis_{current_time}.csv',
                            mime='text/csv',
                        )
st.sidebar.header("历史分析记录")
conn_sidebar=sqlite3.connect("db/results.db")
df_history=pd.read_sql_query("SELECT *FROM results ORDER BY id DESC LIMIT 10",conn_sidebar)
for index, row in df_history.iterrows():
    short_text = row['input_text'][:15] if row['input_text'] else "（空文本）"
    with st.sidebar.expander(f"记录 {row['id']}：{short_text}..."):
        st.write(f"**完整内容：** {row['input_text']}")
        if st.button("删除此记录", key=f"del_{row['id']}"):
            cursor_sidebar = conn_sidebar.cursor()
            cursor_sidebar.execute("DELETE FROM results WHERE id = ?", (row['id'],))
            conn_sidebar.commit()
            st.toast(f"已删除记录 {row['id']}", icon="❎")
            st.rerun()
conn_sidebar.close()