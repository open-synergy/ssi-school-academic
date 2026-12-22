# Fill Subject Choices

> **Module:** `ssi_school_academic`\
> **Extends:** `school_enrollment`\
> **Model:** `school_enrollment`\
> **Menu:** School > Student Activities > Enrollments\
> **Actor:** user in group `User` (School Enrollment)\
> **State:** `draft` / `open`

## Pre-Condition

- **Record:** An enrollment in **Draft** or **On Progress**.
- **Data:** The open curriculum of its school, year and grade has a **Choice** category
  rule with subject lines.
- **Access:** User is in group `User` (School Enrollment).

## Flow

1. Open the **School > Student Activities > Enrollments** menu.
2. Open the enrollment.
3. Click the **Fill Subject Choices** button.
4. On the **Subject Choices** tab, check the rows and change them by hand when needed.

## Post-Condition

- Every choice rule without a row gets rows from the religion of the student, the school
  offer or the previous enrollment.
- Rows that exist are not changed.
