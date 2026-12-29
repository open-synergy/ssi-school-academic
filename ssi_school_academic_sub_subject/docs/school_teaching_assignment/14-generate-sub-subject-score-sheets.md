# Generate Score Sheets of Sub Subject Teachers

> **Module:** `ssi_school_academic_sub_subject`\
> **Extends:** ssi_school_academic — model `school_teaching_assignment`\
> **Model:** `school_teaching_assignment`\
> **Menu:** School > Configuration > Subject & Scoring > Teaching Assignments\
> **Actor:** user in group `User` (School Teaching Assignment)\
> **Requires:** `07-approve`

## Pre-Condition

- **Record:** The Teaching Assignments of the teachers of the sub subjects are **On
  Progress**. Each one has a line whose role is **Main** with the **Sub Subject** of the
  teacher, on the same class and subject.
- **Data:** Each teacher has an employee that is linked to a user.
- **Config:** No score sheet that is not cancelled exists yet for the term, class,
  subject and sub subject of the lines. Approving an assignment already makes these
  score sheets, so this action is for the lines that have none, for example after their
  score sheet was cancelled.
- **Access:** User is in group `User` (School Teaching Assignment) and in a data
  ownership group such as `All` (School Teaching Assignment) to see records of other
  users.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teaching Assignments** menu.
2. Tick the assignments of the teachers of the sub subjects in the list.
3. Click **Action** and choose **Generate Score Sheets**. A dialog opens with the chosen
   assignments.
4. Click the **Generate** button.
5. Read the **Result**: it gives the number of score sheets created and, for each line
   that was skipped, the reason.
6. Click **Close**.

## Post-Condition

- One score sheet in **Draft** status is created for each **Sub Subject** of the class,
  with the term, class, subject, sub subject and teacher of the line, and linked to the
  line. It is owned by the user of the teacher, so each teacher sees only the sheet of
  their own sub subject.
- Running the action again creates no second score sheet for the same sub subject.
- One subject of a class cannot have a main teacher of the whole subject and a main
  teacher of a sub subject at the same time.
