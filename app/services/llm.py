import os
from openai import OpenAI, APIError, RateLimitError

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def generate_answer(prompt: str) -> str:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content


def build_prompt(question: str, papers: list) -> str:
    context_parts = []
    for i, paper in enumerate(papers, start=1):
        words = paper.abstract.split()
        truncated_abstract = " ".join(words[:300])
        context_parts.append(f"[{i}] Title: {paper.title}\nAbstract: {truncated_abstract}")

    context = "\n\n".join(context_parts)

    return (
        "You are a research assistant. Answer the user's question using ONLY the provided paper excerpts below. "
        "Cite papers by number (e.g. [1], [2]). "
        "If the context does not contain enough information to answer, respond with exactly: "
        "\"I don't have enough information to answer that based on the available papers.\"\n\n"
        f"{context}\n\n"
        f"Question: {question}"
    )
