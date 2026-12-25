import os
import numpy as np
from dotenv import load_dotenv
from openai import OpenAI
import io
from pypdf import PdfReader
load_dotenv()
client_sf = OpenAI(
    api_key=os.getenv("SILICONFLOW_API_KEY"),
    base_url="https://api.siliconflow.cn/v1"
)
def cosine_similarity(a,b):
    a=np.array(a)
    b=np.array(b)
    numerator=np.dot(a,b)
    denominator=np.linalg.norm(a)*np.linalg.norm(b)
    return float(numerator/denominator)
def retrieve_chunks_vector(question,chunks,chunk_vectors,top_k=2):
    q_vec=embed_text(question)
    scored_chunks=[]
    for i,(chunk,vec) in enumerate(zip(chunks,chunk_vectors)):
        score=cosine_similarity(q_vec,vec)
        scored_chunks.append((score,i,chunk))
        scored_chunks.sort(key=lambda x:x[0],reverse=True)
    best_chunks=[(score,i,chunk) for score,i,chunk in scored_chunks][:top_k]
    return best_chunks
def embed_text(text):
    resp = client_sf.embeddings.create(
        model="BAAI/bge-m3",
        input=text
    )
    return resp.data[0].embedding
def extract_text(uploaded_file):
    """
    接受Streamlit上传的文件对象,返回纯文本字符串。
    支持.txt和.pdf
    """
    if uploaded_file.name.endswith(".txt"):
        full_text=uploaded_file.read().decode("utf-8")
        return full_text
    elif uploaded_file.name.endswith(".pdf"):
        raw_bytes=uploaded_file.read()
        reader=PdfReader(io.BytesIO(raw_bytes))
        pages_text=[]
        for page in reader.pages:
            text=page.extract_text()or""
            pages_text.append(text)
        concat="\n---\n".join(pages_text)
        return concat
    else:
        return ""
def chunk_text(text,chunk_size=100,overlap=20):
    """
    把长文本切成一段一段。
    chunk_size:每段大概多少字
    overlap:相邻两段重叠多少字（防止一句话被从中切断导致语义丢失）
    """
    chunks=[]
    start=0
    text_length=len(text)
    while start<text_length:
        end=start+chunk_size
        chunk=text[start:end]
        chunks.append(chunk)
        start=end-overlap
        if start<0:
            start=0
    return chunks
def retrieve_chunks_with_scores(question,chunks,top_k=2):
    """
    用最简单的字符重合度,找出核问题最相关的top_k个段落。
    """
    scored_chunks=[]
    stop_words=set("的了吗呢啊吧呀是我你她他它们这那什么怎么如何请问一下")
    clean_q="".join(
        ch for ch in question.replace(" ","").replace("\n","")
        if ch not in stop_words and ch not in"，。、！？：；,.!?"
    )
    question_terms=set() 
    if len(clean_q)>=2:
        for i in range(len(clean_q)-1):
            question_terms.add(clean_q[i:i+2])
    else:
        question_terms=set(clean_q)  
    for i,chunk in enumerate(chunks):
        score=sum(1 for term in question_terms if term in chunk)
        scored_chunks.append((score,i,chunk)) 
        scored_chunks.sort(key=lambda x:x[0],reverse=True)
    best_chunks=[(score,i,chunk) for score,i,chunk in scored_chunks if score>0][:top_k]
    return best_chunks
