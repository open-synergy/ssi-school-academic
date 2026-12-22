# Add Members to Subject Class Group

> **Module:** `ssi_school_academic`\
> **Model:** `school_study_group`\
> **Menu:** School > Configuration > Subject & Scoring > Subject Class Groups\
> **Actor:** user in group `User` (Subject Class Group)\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft** or **On Progress**.
- **Data:** Students with a choice of the subject and no group exist; for an
  **Individual** rule, open enrollments without a choice may be picked.
- **Access:** User is in group `User` (Subject Class Group).

## Flow

1. Open the **School > Configuration > Subject & Scoring > Subject Class Groups** menu.
2. Open the group.
3. Click **Add Members**.
4. Select the **Subject Choices**, or for an individual rule the **Enrollments without
   Choice**.
5. Click **Add**.

## Post-Condition

- The members appear on the **Members** tab.
- A new choice with source **Individual** is made for each picked enrollment.
