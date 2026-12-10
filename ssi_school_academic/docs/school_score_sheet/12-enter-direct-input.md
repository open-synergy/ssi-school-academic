# Enter Direct Input of School Score Sheet

> **Module:** `ssi_school_academic`\
> **Model:** `school_score_sheet`\
> **Menu:** School > Classroom > Score Sheets\
> **Actor:** user in group `User`\
> **State:** `draft` (unchanged)\
> **Requires:** `02-generate-lines`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Config:** The **Subject** of the sheet has **Direct Input** ticked (see
  `docs/school_subject/04-set-direct-input.md`), and has a predicate table.
- **Data:** The sheet has one student row per open enrollment of the class, made by
  `02-generate-lines`.
- **Config:** The subject has a **Description Template** for the predicates that should
  propose a text. A predicate without a template leaves the description as it is.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Classroom > Score Sheets** menu.
2. Open the record to fill.
3. Click the **Edit** button.
4. Open the **Students** tab. The **Scores**, **Columns** and **Learning Objectives**
   tabs are hidden, because a direct input subject has no score line.
5. Click the row of the first student. The row opens in a dialog.
6. In the dialog, fill in the row:
   - **Predicate**: Select the predicate of the student.
   - **Description**: Check the text that the predicate proposed, and edit it when
     needed. The literal **{nickname}** of the template is replaced by the nickname of
     the student, or by the name of the student when there is no nickname.
7. Click **Save & Close**.
8. Repeat steps 5 to 7 for every student.
9. Click the **Save** button.

## Post-Condition

- Each student row keeps the **Predicate** and the **Description**.
- The **Description** proposed by the template can still be edited by hand.
- Status stays **Draft**.
- The predicate and the description are copied to the line of the subject on the report
  card of the student when **Compute Scores** runs on that report card.
- Generating the lines again keeps what was entered.
