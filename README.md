# text2json
本仓库记录我的 AI 应用学习项目：包含结构化文本提取、AI 简历解析、轻量 RAG 文件问答。
## 智能文件聊天室（轻量 RAG）
基于 Streamlit + DeepSeek 的文本知识库问答：
- txt / 文字版 pdf 按 100 字窗口、20 字重叠切块
- 使用硅基流动 `BAAI/bge-m3` 将每个知识块向量化
- 用户问题向量化后，用余弦相似度检索 Top2 知识块
- 设置相似度阈值短路：未命中时不调用 AI，直接回答“文档中没有提到”，防止模型自由发挥
- 命中后结合最近 6 条聊天记忆，流式生成回答
当前功能：
- 支持 txt 与文字版 pdf 上传
- 命中块展示编号、相似度得分、片段
- 多轮上下文记忆（最多 6 条消息）
- 流式输出、清空会话、导出聊天记录 CSV
- 带最小评测集 `eval_questions.csv`，记录系统回答、命中依据与判定
已知局限：
- 当前为 API Embedding + 内存余弦相似度检索，适合学习与轻量文档
- 后续升级向量数据库（Chroma/FAISS）、更多文档格式、OCR 处理扫描版 PDF、调优检索阈值与评测集
## 如何运行
1. 安装依赖：
   ```bash
   pip install streamlit openai python-dotenv pandas pypdf numpy
