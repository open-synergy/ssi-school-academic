# Create Subject Class Group

> **Module:** `ssi_school_academic`\
> **Model:** `school_study_group`\
> **Menu:** School > Configuration > Subject & Scoring > Subject Class Groups\
> **Actor:** user in group `User` (Subject Class Group)\
> **State:** `—` → `draft`

## Pre-Condition

- **Data:** An **Open** curriculum of the school, academic year and grade has a line of
  the subject in a category with a **Choice** rule whose selection basis is
  **Religion**, **Student** or **Individual**.
- **Data:** The **School**, the **Academic Term** and the **Grade** already exist.
- **Access:** User is in group `User` (Subject Class Group).

## Flow

1. Open the **School > Configuration > Subject & Scoring > Subject Class Groups** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **School** _(required)_: Select the school.
   - **Academic Term** _(required)_: Select the term.
   - **Grade** _(required)_: Select the grade of the students.
   - **Subject** _(required)_: Select one of the offered subjects.
4. Click **Save**.

## Post-Condition

- A new Subject Class Group is created in **Draft** status.
- **Curriculum Line**, **Category Rule**, **Weekly Hours** and **Capacity** are filled
  from the open curriculum.
- The document number stays `/` until the group is started.
