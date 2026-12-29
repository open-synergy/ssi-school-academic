# Compute Scores of a Subject with Sub Subjects

> **Module:** `ssi_school_academic_sub_subject`\
> **Extends:** ssi_school_academic — model `school_report_card`\
> **Model:** `school_report_card`\
> **Menu:** School > Classroom > Report Cards\
> **Actor:** user in group `User`\
> **State:** `draft` (unchanged)\
> **Requires:** `02-generate-lines`

## Pre-Condition

- **Record:** Status is **Draft**, and the report card has lines.
- **Data:** The curriculum of the school, academic year and grade is **On Progress** and
  the subject has **Sub Subjects** on its line.
- **Data:** Every sub subject of that line has a score sheet for the same Academic Term
  that is not **Cancelled**, has the student, and has **all** its columns locked
  (`10-lock-column` of the score sheet). For a subject taken in subject class groups,
  this is the score sheet of the group of the student.
- **Config:** An active `policy.template` for this model grants `compute_scores_ok` for
  state `draft` to the actor's group.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Classroom > Report Cards** menu.
2. Open the record to compute.
3. Click the **Compute Scores** button.
4. Click **OK** on the confirmation dialog.
5. Open the **Subjects** tab.

## Post-Condition

- The score of each component of a subject with sub subjects is the plain average of the
  scores of all score sheets of its sub subjects, without weighting by hours. The
  **Final Score** is computed once from these averages, and the **Predicate** follows
  it.
- The action is refused, with a message that names the subject and the sub subjects,
  while a sub subject has no score sheet for the student or has a column that is not
  locked. This also applies to **Generate Lines**.
- A subject without sub subjects is computed as before.
- Status stays **Draft**.
