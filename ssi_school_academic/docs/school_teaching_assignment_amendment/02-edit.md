# Edit School Teaching Assignment Amendment

> **Module:** `ssi_school_academic`
>
> **Model:** `school_teaching_assignment_amendment`
>
> **Menu:** School > Configuration > Subject & Scoring > Teaching Assignment Amendments
>
> **Actor:** user in group `User` (School Teaching Assignment Amendment)
>
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Access:** User is in group `User` (School Teaching Assignment Amendment).

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teaching Assignment
   Amendments** menu.
2. Open the record to edit.
3. Change any of the editable fields: **Teaching Assignment**, **Date**, the **Lines**
   table (add, edit, or remove lines), or **Note**.
4. Click **Save**.

## Post-Condition

- The changes are saved.
- The record still shows **Draft** on the statusbar, with the **Confirm** button
  available in the header.
