# Create Sub Subject

> **Module:** `ssi_school_academic_sub_subject`\
> **Model:** `school_sub_subject`\
> **Menu:** School > Configuration > Subject & Scoring > Sub Subjects\
> **Actor:** user in group `Sub Subject`

## Pre-Condition

- **Data:** The **Subject** the sub subject is a part of already exists.
- **Access:** User is in group `Sub Subject`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Sub Subjects** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Name** _(required)_: Enter the name of the sub subject (e.g. "Conversation").
   - **Code** _(required)_: Enter a unique code identifying this sub subject, or enter
     **/** if you do not need a unique identifier.
   - **Subject** _(required)_: Select the subject this is a part of (e.g. "English").
4. Click **Save**.

## Post-Condition

- A new Sub Subject record is created and active.
- It can be picked on a curriculum line of the same subject.
