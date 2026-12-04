# Generate Score Sheets from Teaching Assignment

> **Module:** `ssi_school_academic`\
> **Model:** `school_teaching_assignment`\
> **Menu:** School > Configuration > Subject & Scoring > Teaching Assignments\
> **Actor:** user in group `User` (School Teaching Assignment)\
> **Requires:** `07-approve`

## Pre-Condition

- **Record:** The Teaching Assignment is **On Progress** and has at least one line whose
  role is **Main**. An assignment in any other status is skipped.
- **Data:** The teacher of the assignment has an employee that is linked to a user.
- **Config:** No score sheet that is not cancelled exists yet for the term, class and
  subject of the line, otherwise that line is skipped. Approving the assignment already
  makes these score sheets, so this action is for the lines that have none, for example
  after their score sheet was cancelled.
- **Access:** User is in group `User` (School Teaching Assignment) and in a data
  ownership group such as `All` (School Teaching Assignment) to see records of other
  users.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teaching Assignments** menu.
2. Open the Teaching Assignment, or tick several assignments in the list.
3. Click **Action** and choose **Generate Score Sheets**. A dialog opens with the chosen
   assignments.
4. Click the **Generate** button.
5. Read the **Result**: it gives the number of score sheets created and, for each line
   that was skipped, the reason.
6. Click **Close**.

## Post-Condition

- One score sheet in **Draft** status is created for every **Main** line that had none,
  with the term, class, subject and teacher of the line, and linked to the line. The
  score sheet has a line for every open enrollment of the class and every active score
  component.
- The score sheet is owned by the user of the teacher, so only that teacher sees it.
- A line that already has a score sheet that is not cancelled, a teacher without a user,
  and an assignment that is not **On Progress** are skipped and named in the **Result**.
  Lines whose role is **Assistant** get no score sheet.
