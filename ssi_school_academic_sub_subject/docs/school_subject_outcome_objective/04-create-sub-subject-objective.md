# Create Learning Objective of a Sub Subject

> **Module:** `ssi_school_academic_sub_subject`\
> **Extends:** ssi_school_academic — model `school_subject_outcome_objective`\
> **Model:** `school_subject_outcome_objective`\
> **Menu:** School > Configuration > Subject & Scoring > Learning Objectives\
> **Actor:** teacher, user in group `User` of the Score Sheet

## Pre-Condition

- **Record:** The **Subject Outcome** (CP) the objective belongs to already exists.
- **Data:** A **Sub Subject** of the subject of the Subject Outcome exists.
- **Data:** The teacher has a teaching assignment line with the role **Main** for that
  Sub Subject, or for the whole subject, in an active **Teaching Assignment**, for the
  Grade and the Academic Term of the Subject Outcome, and the Academic Term is **On
  progress**.
- **Access:** User is in group `User` of the Score Sheet, or in group
  `Learning Objective`. A user in group `Learning Objective` is not limited to a
  teaching assignment.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Learning Objectives** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Learning Outcome** _(required)_: Select the Subject Outcome the objective belongs
     to.
   - **Code** _(required)_: Enter the short code of the objective.
   - **Description** _(required)_: Enter the sentence printed on the report card.
4. Check that the **Subject** is filled in from the Learning Outcome.
5. Fill in **Sub Subject**: Select the sub subject of that subject.
6. Click **Save**.

## Post-Condition

- A new Learning Objective is created with its Sub Subject. The teacher of that Sub
  Subject sees it, and a teacher of another Sub Subject does not.
- A Sub Subject of another subject is refused on save.
- An objective without a Sub Subject stays visible to every Sub Subject teacher of the
  subject, so it can be linked to its Sub Subject by editing it.
- A score sheet of a Sub Subject offers only the objectives of that Sub Subject, needs
  at least one of them to be confirmed, and composes the narrative from the assessment
  journal lines of those objectives only.
