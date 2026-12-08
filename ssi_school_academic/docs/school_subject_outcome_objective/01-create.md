# Create Learning Objective

> **Module:** `ssi_school_academic`\
> **Model:** `school_subject_outcome_objective`\
> **Menu:** School > Configuration > Subject & Scoring > Learning Objectives\
> **Actor:** teacher, user in group `User` of the Score Sheet

## Pre-Condition

- **Record:** The **Subject Outcome** (CP) the objective belongs to already exists.
- **Data:** The teacher has a teaching assignment line with the role **Main**, in an
  active **Teaching Assignment**, for the Subject, the Grade and the Academic Term of
  the Subject Outcome, and the Academic Term is **On progress**.
- **Access:** User is in group `User` of the Score Sheet, or in group
  `Learning Objective`. A user in group `Learning Objective` is not limited to a
  teaching assignment.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Learning Objectives** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Learning Outcome** _(required)_: Select the Subject Outcome the objective belongs
     to.
   - **Code** _(required)_: Enter the short code of the objective, for example "TP 1".
   - **Description** _(required)_: Enter the sentence printed on the report card.
   - **Sequence**: Enter the order of the objective.
4. Check that the **Subject**, the **Grade** and the **Academic Term** are filled in
   from the Learning Outcome.
5. Fill in **Sub-Element**: Select the sub-element that groups the objective. Only the
   sub-elements of the same subject, valid for the grade, are offered. It is optional.
6. Open the **Indicators** tab, click **Add a line** for each indicator (IKTP), and fill
   in the line:
   - **Code** _(required)_: Enter the code of the indicator, for example "1.4.a".
   - **Description** _(required)_: Enter the description of the indicator.
   - **Sequence**: Drag the line to set the order of the indicators.
7. Click **Save**.

## Post-Condition

- A new Learning Objective is created under the chosen Subject Outcome, with its
  indicators. Its Subject, Grade and Academic Term are the ones of the Subject Outcome.
- A Sub-Element of another subject, or one that lists grades without the grade of the
  Subject Outcome, is refused on save. The indicators are deleted with the objective.
- If the Subject, the Grade and the Academic Term of the Subject Outcome do not match a
  main line of the teacher, the save is refused with an access error and nothing is
  created. A teacher in the Score Sheet User group reads only the objectives of the own
  main teaching lines, the objectives created by the teacher, and the objectives chosen
  on a score sheet of the teacher; the Score Sheet Validator and Learning Objective
  groups read every objective.
- The **Score Sheet Components** of the objective stay empty until a teacher chooses the
  objective on a score sheet.
