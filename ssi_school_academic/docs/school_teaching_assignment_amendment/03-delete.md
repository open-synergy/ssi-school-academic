# Delete School Teaching Assignment Amendment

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
2. Select the record to delete (or open it).
3. Click the **Action** menu, then **Delete**. When deleting from the list, select the
   record's checkbox first.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- The Teaching Assignment Amendment document, along with all of its lines, no longer
  exists.
- The Teaching Assignment and its lines are unaffected.
