# Delete Learning Objective

> **Module:** `ssi_school_academic`\
> **Model:** `school_subject_outcome_objective`\
> **Menu:** School > Configuration > Subject & Scoring > Learning Objectives\
> **Actor:** teacher, user in group `User` of the Score Sheet\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** The Learning Objective already exists.
- **Data:** The teacher has a teaching assignment line with the role **Main**, in an
  active **Teaching Assignment**, for the Subject, the Grade and the Academic Term of
  the objective, and the Academic Term is **On progress**.
- **Data:** The objective is not chosen on any score sheet column.
- **Access:** User is in group `User` of the Score Sheet, or in group
  `Learning Objective`. A user in group `Learning Objective` is not limited to a
  teaching assignment.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Learning Objectives** menu.
2. Find and open the record to delete.
3. Click **Action** > **Delete**.
4. Click **OK** to confirm.

## Post-Condition

- The Learning Objective is permanently removed from the system, and it is no longer
  listed.
- If the objective is out of the teaching of the teacher, the deletion is refused with
  an access error and nothing is deleted.
- If the objective is chosen on a score sheet column, the deletion is refused with an
  error and nothing is deleted.
