# Enter Direct Input Report Card Line

> **Module:** `ssi_school_academic`\
> **Model:** `school_report_card_line`\
> **Menu:** School > Classroom > Subject Report Card Entry\
> **Actor:** user in group `Subject Teacher`\
> **Requires:** `docs/school_subject/04-set-direct-input.md`

## Pre-Condition

- **Record:** A draft Report Card already has a line of a Subject with **Direct Input**
  ticked.
- **Record:** An open Teaching Assignment lists the user as the main teacher of that
  Subject in the homeroom of the student.
- **Access:** User is in group `Subject Teacher`.

## Flow

1. Open the **School > Classroom > Subject Report Card Entry** menu. Only the lines of
   the Subjects the user teaches are shown.
2. Click the **Predicate** cell of a line and select the predicate of the student. Only
   the predicates of the table of the Subject can be selected. The **Learning Objective
   Achievement** cell is then filled from the Description Template of the predicate,
   with the nickname of the student; edit the text when needed.
3. Click **Save**.

## Post-Condition

- The predicate and the description are saved on the line.
- The values are kept when **Compute Scores** or **Refill Learning Objective** runs on
  the Report Card.
- The lines can no longer be changed once the Report Card leaves the draft state, and
  the user cannot change the lines of a Subject taught by another teacher.
