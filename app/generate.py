from langchain_ollama import ChatOllama


# Create the local LLM
llm = ChatOllama(
    model="llama3.2:latest",
    temperature=0
)


def generate_answer(question: str, context: str) -> str:
    """
    Generate an answer using the user's question
    and the relevant PDF context.
    """

    prompt = f"""
You are a helpful PDF question-answering assistant.

Answer the user's question using ONLY the provided context.

If the answer cannot be found in the context, say:
"I could not find the answer in the provided document."

Context:
{context}

Question:
{question}

Answer:
"""

    response = llm.invoke(prompt)

    return response.content