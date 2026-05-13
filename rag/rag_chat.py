from backend.app.services.kimi_client import ask_kimi as ask_ai

from rag.retriever import get_retriever


def ask_rag(question):
    retriever = get_retriever()
    docs = retriever.invoke(question)
    context = "\n\n".join(
        [doc.page_content for doc in docs]
    )

    prompt = f"""
你是一名教学数据分析专家。

请基于以下知识库内容回答问题。

知识库内容：
{context}

问题：
{question}

要求：
1. 回答要专业；
2. 要结合教学场景；
3. 给出可执行建议；
4. 如果知识不足，要明确说明。
"""

    return ask_ai(prompt)
