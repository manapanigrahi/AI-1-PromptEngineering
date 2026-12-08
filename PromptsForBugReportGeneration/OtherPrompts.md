#From raw/messy notes:
Here are my raw testing notes, written quickly while testing. Clean them up
into a proper bug report with clear steps to reproduce, expected vs actual
result, and suggested severity. Flag anything that's ambiguous or missing
information before finalizing.

Notes: [paste rough notes]

#From a screenshot or error log:
I'm attaching a screenshot/error log of a bug. Based on this, write a bug
report with: Title, Steps to Reproduce (infer likely steps if not obvious
and mark them as "assumed"), Expected Result, Actual Result, and a guess at
the root cause / affected module.

#Duplicate / similar bug check prompt:
Here is a new bug report and a list of 5 existing bug titles/descriptions
from our tracker. Tell me if the new one is likely a duplicate, a variant,
or genuinely new, and explain why.

New bug: [paste]
Existing bugs: [paste list]

#Root cause hypothesis (for dev handoff):
Based on this bug report and the relevant code snippet/API response below,
list 2-3 likely root causes an engineer should investigate first, ranked
by likelihood. Do not claim certainty — frame these as hypotheses.

Bug: [paste]
Code/API response: [paste]

#Batch conversion (multiple bugs at once):
I'm pasting a list of issues found during a test session, one per line.
Convert each into a separate bug report using this exact template:
[Title | Severity | Steps | Expected | Actual]
Keep them in the same order. If a line lacks enough detail for a field,
write "Needs info" instead of guessing.

Issues: [paste list]