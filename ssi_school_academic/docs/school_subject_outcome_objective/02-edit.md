# Edit Learning Objective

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
- **Access:** User is in group `User` of the Score Sheet, or in group
  `Learning Objective`. A user in group `Learning Objective` is not limited to a
  teaching assignment.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Learning Objectives** menu.
2. Find and open the record to edit, then click **Edit**.
3. Change the **Description**.
4. Click **Save**.

## Post-Condition

- The record is updated with the new description.
- The score sheet components already linked to the objective are kept.
- If the objective is out of the teaching of the teacher, or the **Learning Outcome** is
  moved to a Subject Outcome out of it, the save is refused with an access error.
