import streamlit as st
import ai_tools
import os
st.set_page_config(page_title="智能文件聊天室", page_icon="💬")
st.title("智能文件聊天室")
st.info("请先上传一个 .txt 文件，然后在下方和我聊天吧")
if"messages"not in st.session_state:
    st.session_state.messages=[]
with st.sidebar:
    st.header("知识库")
    uploaded_file = st.file_uploader("上传txt文件", type=["txt"])
    st.divider()
    if st.button("清空聊天记录"):
        st.session_state.messages=[]
        st.rerun()
if uploaded_file is not None:
    st.session_state.file_content=uploaded_file.read().decode("utf-8")
    st.success("文件已加载到记忆！")
else:
    st.session_state.file_content=""
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
if prompt :=st.chat_input("问我关于文件的问题..."):
    if not st.session_state.file_content:
        st.warning("请先在左侧上传文件哦！")
    else:
        st.session_state.messages.append({"role":"user","content":prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("思考中..."):
                final_prompt= f"""
                你是一个文档阅读助手。请严格根据下面提供的【背景知识】来回答【用户问题】。
                请结合前面聊天记录理解用户的问题(比如"他/她/它"指代是什么).
                如果你在背景知识里找不到答案，请直接回答“文档中没有提到”，绝不允许自己编造。
                【背景知识】：
                {st.session_state.file_content}         
                请用 json 格式输出，包含 "answer" 字段。
                """
                recent_history=st.session_state.messages[-6:]
                data = ai_tools.ask_ai(final_prompt,history=recent_history)
                if "error" in data:
                    response=f"出错了：{data['error']}"
                else:
                    raw_answer=data.get('answer',"")
                    if not raw_answer or raw_answer.strip()=="":
                        response="文档中没有提到,或者我理解不了这个代词..."
                    else:
                        response=raw_answer
                st.markdown(response)
                st.session_state.messages.append({"role":"assistant","content":response})