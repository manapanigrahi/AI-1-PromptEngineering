from collections import Counter

def self_consistency(prompt, n=5):
    answers = []
    for _ in range(n):
        response = call_llm(prompt, temperature=0.7)  # your LLM call
        answers.append(extract_final_answer(response))
    return Counter(answers).most_common(1)[0][0]

prompt = """Q: When I was 6, my sister was half my age. Now I'm 70. How old is my sister?

Let's think step by step, and end with "Final answer: <number>"."""