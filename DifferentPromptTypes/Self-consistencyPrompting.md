# Self-Consistency Prompting

**Self-consistency** is a prompting technique where you sample **multiple different reasoning paths** from a language model for the same question, then choose the **most common final answer** (majority vote). It was introduced by Wang et al. (2022) as an improvement over standard chain-of-thought (CoT) prompting.

---

## Core Idea

A tricky problem can usually be solved in several valid ways. If many independent reasoning paths arrive at the same answer, that answer is more likely to be correct than one produced by a single path.

---

## How It Works

1. **Prompt with chain-of-thought** (e.g., "Let's think step by step").
2. **Sample multiple outputs** using a non-zero temperature so reasoning paths differ.
3. **Extract the final answer** from each output.
4. **Majority vote**: pick the answer that appears most often.

```
            Question
               |
   +-----------+-----------+
   v           v           v
Path 1       Path 2      Path 3   ...
 -> 67        -> 67       -> 35
   +-----------+-----------+
               v
       Majority vote -> 67
```

---

## Example

**Question:** *When I was 6, my sister was half my age. Now I'm 70. How old is my sister?*

| Path | Reasoning (summary) | Answer |
|---|---|---|
| 1 | Sister was 3, so she is 3 years younger. 70 - 3 | **67** |
| 2 | Age gap is 6 - 3 = 3. 70 - 3 | **67** |
| 3 | Half of 70 is 35 | **35** (wrong) |
| 4 | Sister is 3 years younger. 70 - 3 | **67** |
| 5 | Age gap is 3, so 67 | **67** |

**Majority answer: 67**

---

## Example Prompts

### Zero-Shot CoT Prompt

```
Q: A shop sells pencils at 3 for $2. Maria buys 12 pencils and pays
with a $10 bill. How much change does she get?

Let's think step by step, and end with "Final answer: <number>".
```

### Few-Shot CoT Prompt (classic form)

```
Q: There are 15 trees in the grove. Workers plant more trees today.
After they finish, there are 21 trees. How many trees did they plant?
A: There are 15 trees originally and 21 after planting. So they planted
21 - 15 = 6 trees. Final answer: 6

Q: If there are 3 cars in the parking lot and 2 more arrive, how many
cars are in the lot?
A: There are 3 cars originally. 2 more arrive, so 3 + 2 = 5.
Final answer: 5

Q: When I was 6, my sister was half my age. Now I'm 70. How old is my
sister?
A:
```

### Single-Prompt Variant (no code)

If you can't run the prompt multiple times, approximate it in one prompt:

```
Solve this problem using three different approaches. Then compare the
results and give the answer that most approaches agree on.

Problem: When I was 6, my sister was half my age. Now I'm 70.
How old is my sister?
```

> This is weaker than true self-consistency because the paths are generated in one pass and can influence each other, but it works when API access is limited.

---

## Implementation

```python
from collections import Counter
import re

prompt = """Q: When I was 6, my sister was half my age. Now I'm 70.
How old is my sister?

Let's think step by step, and end with "Final answer: <number>"."""

def extract_answer(text):
    match = re.search(r"Final answer:\s*(\d+)", text)
    return match.group(1) if match else None

def self_consistency(prompt, n=5):
    answers = []
    for _ in range(n):
        response = call_llm(prompt, temperature=0.7)  # your LLM call
        answer = extract_answer(response)
        if answer:
            answers.append(answer)
    return Counter(answers).most_common(1)[0][0]

print(self_consistency(prompt))  # 67
```

---

## Why It Works

- Errors in individual reasoning chains tend to be **random and diverse**, while correct answers tend to **converge**.
- It reduces the impact of a single flawed step or an unlucky generation.

---

## Pros and Cons

| Pros | Cons |
|---|---|
| Notable accuracy gains on math, logic, and commonsense reasoning | Costs **N times** the tokens and latency |
| No fine-tuning or extra training needed | Needs a clearly extractable final answer |
| Works with any model | Less useful for open-ended or creative tasks |
| Easy to implement | Gains shrink if the model is consistently wrong |

---

## Practical Tips

- Use **temperature around 0.5 to 0.8** to get diverse reasoning.
- Typically **5 to 20 samples** are enough; returns diminish after that.
- Use a fixed output format such as `Final answer: <value>` to make extraction easy.
- Normalize answers before voting (e.g., "67", "67 years", and "sixty-seven" should count as the same).
- The prompt stays identical across runs; only the sampling varies.
- For open-ended outputs, variants such as **universal self-consistency** have the model pick the most consistent response among candidates.

---

## Related Techniques

| Technique | Description |
|---|---|
| **Chain-of-Thought (CoT)** | A single reasoning path; self-consistency builds on it |
| **Tree of Thoughts** | Explores and evaluates branching reasoning steps |
| **Best-of-N sampling** | Picks the best output using a scorer rather than a vote |

---

## Reference

- Wang et al. (2022), *Self-Consistency Improves Chain of Thought Reasoning in Language Models*