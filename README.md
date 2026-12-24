# text2json
本仓库记录我的AI引用学习项目：包含结构化文本提取、AI简历解析、轻量RAG文件回答。
## 智能文件聊天室（轻量RAG）
基于Streamlit+Deepseek的文本知识库问答：txt按100字窗口、20字重叠切块，用连续双字词重合度检索Top2且过滤0分块，再流式生成回答。
已知局限：当前为字符重合检索，后续升级Embedding+向量库，并增加来源引用与测评集。
当前功能：支持txt上传与文字版pdf，命中块展示编号、得分、片段；未命中直接回答文档中没有提到。支持多轮上下文记忆（最多六条）。支持流式输出、清空会话、导出聊天记录CSV。
## 如何运行
1. 安装依赖：`pip install streamlit openai python-dotenv pandas pypdf`
2. 在 `.env` 配置 `OPENAI_API_KEY` 和 `BASE_URL`
3. 启动：`streamlit run src/chat_with_file.py`
