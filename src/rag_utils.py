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
def retrieve_chunks(question,chunks,top_k=2):
    """
    用最简单的字符重合度,找出核问题最相关的top_k个段落。
    """
    scored_chunks=[]
    question_chars=set(question.replace(" ","").replace("\n",""))
    for chunk in chunks:
        score=sum(1 for ch in question_chars if ch in chunk)
        scored_chunks.append((score,chunk))
    scored_chunks.sort(key=lambda x:x[0],reverse=True)
    best_chunks=[chunk for score,chunk in scored_chunks[:top_k]]
    return best_chunks