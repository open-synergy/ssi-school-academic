# Form Subject Class Groups

> **Module:** `ssi_school_academic`\
> **Model:** `school_study_group`\
> **Menu:** School > Configuration > Subject & Scoring > Form Subject Class Groups\
> **Actor:** user in group `User` (Subject Class Group)\
> **State:** `—` → `draft`

## Pre-Condition

- **Data:** Open enrollments of the grade have subject choices without a group.
- **Access:** User is in group `User` (Subject Class Group).

## Flow

1. Open the **School > Configuration > Subject & Scoring > Form Subject Class Groups**
   menu.
2. Fill in the required fields:
   - **School** _(required)_: Select the school.
   - **Academic Term** _(required)_: Select the term.
   - **Grade** _(required)_: Select the grade.
   - **Category** and **Subject**: Optionally limit the groups.
3. Click **Form Groups**.

## Post-Condition

- Draft groups are created, as many per subject as the members need.
- **Result** lists the groups created, the students without a religion and the subjects
  without interest.
- Groups that are already **On Progress** are not changed.
