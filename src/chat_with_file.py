import streamlit as st
import ai_tools
import os
import pandas as pd
import rag_utils
if "messages" not in st.session_state:
    st.session_state.messages = []
if "file_content" not in st.session_state:
    st.session_state.file_content = ""
if "chunks" not in st.session_state:
    st.session_state.chunks = []
if "chunk_vectors" not in st.session_state:
    st.session_state.chunk_vectors = []
st.set_page_config(page_title="智能文件聊天室", page_icon="💬")
st.title("智能文件聊天室")
st.info("欢迎来到知识问答游戏,上传你的知识库,然后提出问题来考考我吧！")
with st.sidebar:
    st.header("知识库")
    uploaded_file = st.file_uploader("上传txt或pdf文件", type=["txt","pdf"])
    st.divider()
    if st.button("清空聊天记录"):
        st.session_state.messages=[]
        st.rerun()
    csv_text = "role,content\n"
    for x in st.session_state.messages:
        role = x['role']
        content = x['content']
        csv_text += f'"{role}","{content}"\n'
    if len(st.session_state.messages) > 0:
        st.download_button(
            label="下载记录(CSV)",
            data=csv_text.encode('utf-8'), 
            file_name="chat_messages.csv",
            mime="text/csv"
        )
if uploaded_file is not None:
    full_text=rag_utils.extract_text(uploaded_file)
    st.session_state.file_content=full_text
    st.session_state.chunks=rag_utils.chunk_text(full_text)
    st.session_state.chunk_vectors = [
    rag_utils.embed_text(chunk) for chunk in st.session_state.chunks
    ]
    st.success(f"文件已加载，共切成{len(st.session_state.chunks)}个小方块！")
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
                hits = rag_utils.retrieve_chunks_vector(
                prompt, st.session_state.chunks, st.session_state.chunk_vectors, top_k=2
            )
                if not hits or hits[0][0]<0.6:
                    full_response = "文档中没有提到。"
                    st.markdown(full_response)
                    with st.expander("查看本次检索命中的知识块"):
                        st.text("未命中任何知识块")
                else:
                    related_text = "\n---\n".join(chunk for score, i, chunk in hits)
                    final_prompt = f"""
                    你是一个文档阅读助手。请严格基于下面提供的参考资料回答用户问题。
                    【重要要求】：回答时直接自然地说出答案，绝对不要在回答开头或结尾出现“根据背景知识”、“根据文档”、“根据参考资料”等字样。
                    请结合前面聊天记录理解用户的问题（比如“他/她/它”指代的是什么）。
                    如果参考资料里找不到答案，请直接回答“文档中没有提到”，绝不允许自己编造。
                    【参考资料】
                    {related_text}
                    """
                    recent_history = st.session_state.messages[-6:]
                    stream = ai_tools.ask_ai_stream(final_prompt, history=recent_history)
                    full_response = st.write_stream(stream)
                    with st.expander("查看本次检索命中的知识块"):
                        for score, i, chunk in hits:
                            st.text(f"[块#{i}|得分{score:.2}]")
                            st.text(chunk)
                            st.text("-" * 30)
        st.session_state.messages.append({"role": "assistant", "content": full_response})
