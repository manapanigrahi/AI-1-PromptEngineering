# Defination:
Your task is to solve the target problem below. Before solving it, recall 3 relevant and distinct problems that share a similar underlying structure or logic.

## Target Problem:
{{ problem }}

## Instructions:
1. **Relevant Problems:** Generate 3 distinct examples of similar problems (using different scenarios, numbers, or variables). For each example, write:
   - Q: [Problem description]
   - A: [Step-by-step solution]
2. **Solve the Target Problem:** Using the reasoning patterns from the examples above, solve the target problem step-by-step and state the final answer clearly.

# Explanations:
Your task is to write a Python function to solve the target problem. Before writing the final code, recall 2 relevant and distinct algorithmic problems that use a similar pattern, and explain their solutions.

## Target Problem:
Given a list of daily API response latencies (in milliseconds), find the maximum average latency of any contiguous subarray of length `k`.

## Instructions:
1. Relevant Problems: Describe 2 distinct problems that use the same core algorithmic pattern and show how to solve them.
2. Solve the Target Problem: Apply that pattern to write an optimal O(n) Python function for the target problem.

# Example (Root cause Analysis):
You are a Senior SDET debugging an automated test failure. Before diagnosing the target failure below, recall 2 distinct, real-world test automation failures that share a similar symptom pattern, and explain their root causes and fixes.

## Target Test Failure:
- Framework: Playwright (Python)
- Action: page.locator("button:has-text('Confirm Order')").click()
- Error: TimeoutError: Locator.click: Timeout 30000ms exceeded. 
  Call log:
  - waiting for locator("button:has-text('Confirm Order')")
  - locator resolved to <button disabled class="btn-primary">Confirm Order</button>
  - attempting click action
  - waiting for element to be visible, enabled and stable
  - element is not enabled - retrying click action

## Instructions:
1. **Relevant Past Failure Analogies:** Generate 2 distinct examples of automation failures involving elements that are visible in the DOM but fail actionability checks (such as being disabled, obscured, or detached). Include:
   - Symptom
   - Underlying Root Cause
   - Fix
2. **Diagnose & Fix Target Failure:** Apply the reasoning from your examples to explain why the target test timed out and provide the exact Playwright fix.


# Example (Generating Edge-Case Test Data for Complex Business Rules):
You are a QA Architect designing a test suite for a new feature. Before writing test cases for our target feature, recall 2 distinct software systems from other domains that handle similar resource-allocation or concurrency constraints, and list the classic edge-case bugs that occur in them.

## Target Feature:
A promotional coupon service where users can apply a single-use discount code (`SAVE20`) at checkout. Each coupon has a global redemption cap of 100 uses across all users.

## Instructions:
1. **Analogous Domain Systems:** Identify 2 distinct systems with similar constraint mechanics (e.g., limited capacity + single-use per user) and list 2 critical edge cases for each.
2. **Target Test Cases:** Transfer those exact failure patterns into 5 high-impact negative and concurrency test cases for our coupon service (include preconditions, steps, and expected results).
