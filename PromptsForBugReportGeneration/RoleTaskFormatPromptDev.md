#ROLE: You are a QA engineer writing a clear, actionable bug report.

#CONTEXT: I observed this issue: [As mentioned below "Sample scenario" section]

#TASK: Convert this into a formal bug report.

#FORMAT:
- Title (short, specific)
- Severity (Critical/High/Medium/Low) (consider "Severity and priority reasoning" section below as well)
- Priority (P1-P4) (consider "Severity and priority reasoning" section below as well)
- Environment (browser, OS, build/version)
- Preconditions
- Steps to Reproduce (numbered)
- Expected Result
- Actual Result
- Attachments/Evidence (placeholder)

#Output: 
- Generate a file name as current file name.txt(consider Instruction section below as well) under a folder name "Output" in current folder

#Instruction: 
- For every run generate a new output file with next number added.Example - RoleTaskFormatPrompt_1.txt, RoleTaskFormatPrompt_2.txt etc.
- Rewrite this bug report so a developer can reproduce it without asking follow-up questions. Make the steps atomic (one action per step), remove vague words like "sometimes" or "doesn't work properly" by asking me what
I actually observed, and add exact input values, URLs, and error messages where I've provided them.



#Severity and priority reasoning:
Determine the Severity (impact on the system: Critical/High/Medium/Low) and Priority (urgency to fix: P1-P4) separately, with one-line justification for each. Consider: does it block a core workflow, is there a workaround,
how many users are affected, and is there financial/data/security impact.

# Sample scenario: Tester notices: on the checkout page, when a user applies an expired coupon code, the discount is still applied to the total instead of showing an error. Tested on Chrome, desktop, staging environment. 