# Requirement Verification Questions - Module 3a

## Question 1: What should happen when an employee has no claims?
When the tool is called by an employee who exists in `employees.csv` but has no rows in `expense_claims.csv`, what should it return?

**A. An error message saying "No claims found"**  
**B. An empty list `[]`** ← Recommended (matches how most list APIs work: no data means empty list, not an error)  
**C. null**  
**D. A message object like `{"message": "You have no claims"}`**  
**E. Other (please describe)**

[Answer]: B. An empty list `[]`

---

## Question 2: How should dates be sorted for "newest first"?
The requirement says claims come "newest first". Which date field should control the order?

**A. `expense_date` (when the expense happened)** ← Recommended (employees think of "my recent expenses" by when they spent the money)  
**B. `submitted_on` (when the claim was filed)**  
**C. Other (please describe)**

[Answer]: A. `expense_date` (when the expense happened)

---

## Question 3: What should happen if the asker_id is in the request but not in employees.csv?
For example, `tools_check.py --as E999` where E999 doesn't exist in the employee list.

**A. Return an empty list `[]`** ← Recommended (simpler: unknown employee = no claims. The test expects this.)  
**B. Raise an error "Unknown employee"**  
**C. Other (please describe)**

[Answer]: A. Return an empty list `[]`

---

## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **All fields from the CSV go into the JSON response**, in the same order as the CSV columns: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

2. **The CSV file path is `data/expense_claims.csv`** relative to the project root (where `server.py` runs).

3. **The tool returns valid JSON in all cases**, including when the list is empty.

4. **Amounts stay as numbers** in the JSON (not strings), since they are numeric in the CSV.

5. **Empty fields** (like `decided_by` for pending claims) will be empty strings `""` in the JSON, matching how Python's CSV reader handles them.

6. **The tool doesn't validate** claim data (for example, checking if dates are valid or amounts are positive). It returns the CSV rows as-is.
