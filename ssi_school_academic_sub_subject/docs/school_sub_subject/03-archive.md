# Archive Sub Subject

> **Module:** `ssi_school_academic_sub_subject`\
> **Model:** `school_sub_subject`\
> **Menu:** School > Configuration > Subject & Scoring > Sub Subjects\
> **Actor:** user in group `Sub Subject`\
> **Active:** `true` → `false`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** The Sub Subject is currently active.
- **Access:** User is in group `Sub Subject`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Sub Subjects** menu.
2. Select the record to archive (check the checkbox).
3. Click **Action** > **Archive**.
4. Click **OK** to confirm.

## Post-Condition

- The record is archived and no longer appears in the default list view.
- Archived Sub Subjects cannot be selected in new records.
