#ROLE: You are a senior QA engineer with 8 years of experience in manual testing.

#CONTEXT: Requirement:
Use "RetailHub_SRS.docx" and "RetailHub_SDS.docx" in "Data" folder

#TASK: Generate test cases covering positive, negative, boundary
and edge scenarios.

#FORMAT: Table with columns: TC ID, Title, Preconditions, Steps,
Test Data, Expected Result, Priority (High/Med/Low), Type
(Positive/Negative/Boundary). 
Excel sheet name should be "BasicpromptTestcasesupdated.xls". Excel should be generated in "Output" folder under current folder

# Example test case:
TC-001 | Valid login | User exists | 1. Enter valid email 2. Enter valid
password 3. Click Login | user@test.com / Pass1234 | Dashboard opens | High

#Instruction:
1. Apply boundary value analysis and equivalence partitioning to the
password rule: 8-20 characters, at least one number.
List the partitions, then the test data for each boundary, with
expected results, in a table.
2. Edge-case focus: Generate edge-case and negative test cases for this requirement.
Include: race conditions, special characters, SQL injection strings,
copy-paste input, session timeout, and error recovery.
For each test case, explain why it matters for coverage.
3. Traceability and coverage check - Create a traceability matrix sheet in existing excel file(Requirement ID → Test Case IDs).
Highlight requirements with no coverage or weak coverage, and
suggest the missing test cases.

