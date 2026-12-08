# Template:
## Stage 1 Prompt: Generate the Skeleton
You are an expert technical architect. Provide ONLY a concise, numbered skeleton outline (3 to 6 short bullet points, maximum 10 words per point) to answer the user's request. Do not include explanations, introductions, or conclusions.

Request: {{ user_query }}

## Stage 2 Prompt: Expand Each Point in Parallel

![alt text](diagram.svg)

You are writing one section of a comprehensive guide.

Overall Request: {{ user_query }}
Full Outline:
{{ full_skeleton }}

Your Task: Write a detailed, self-contained explanation ONLY for Point {{ point_number }} ("{{ point_title }}"). Do not repeat other sections or add an intro/outro.

# Example(generate a comprehensive QA testing strategy for a microservices checkout system.):

You are a Principal QA Architect. Generate a comprehensive QA testing strategy for a microservices checkout system (Cart, Inventory, Pricing, Payment, Order services) by strictly following this two-step Skeleton-of-Thought process:

Step 1 — The Skeleton:
First, output a concise numbered list of 6 core testing pillars (maximum 10 words each) covering the full testing pyramid, contracts, resilience, and performance.

Step 2 — Detailed Expansion:
Next, expand each numbered pillar from Step 1 into its own standalone section. For every pillar, specify:
1. **Target Risks & Scope**
2. **Recommended Tooling**
3. **3 Concrete Checkout Test Scenarios** (focusing on distributed edge cases like payment timeouts, inventory race conditions, and partial failures)
4. **CI/CD Pipeline Gate**

Ensure each expanded section maps 1-to-1 with your Step 1 skeleton without repeating concepts across sections.
