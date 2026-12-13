# Compose Student Narrative of School Score Sheet

> **Module:** `ssi_school_academic`\
> **Model:** `school_score_sheet`\
> **Menu:** School > Classroom > Score Sheets\
> **Actor:** user in group `User`\
> **State:** `draft` (unchanged)\
> **Requires:** `02-generate-lines`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Config:** The **Subject** of the sheet has **Direct Input** ticked (see
  `docs/school_subject/04-set-direct-input.md`).
- **Data:** The sheet has one student row per open enrollment of the class, made by
  `02-generate-lines`.
- **Data:** An assessment journal that is not cancelled has lines of the type **Learning
  Objective Achievement** for the student, with a **Learning Objective** of the subject
  and of the academic term of the sheet, and an **Achievement Level**.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Classroom > Score Sheets** menu.
2. Open the record to fill.
3. Open the **Students** tab.
4. Click the **Compose Narrative from Journal** button on the row of the student.

## Post-Condition

- The **Description** of that student row is replaced by sentences built from the
  journal lines of the student, as described in `14-fill-from-assessment-journal`. The
  other student rows are not touched.
- A student without a usable journal line keeps the description.
- The description can still be edited by hand (see `12-enter-direct-input`).
- Status stays **Draft**.
- The button is hidden unless the sheet is **Draft** and the subject is entered
  directly.
