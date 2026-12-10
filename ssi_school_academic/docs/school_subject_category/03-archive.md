# Archive Subject Category

> **Module:** `ssi_school_academic`\
> **Model:** `school_subject_category`\
> **Menu:** School > Configuration > Subject & Scoring > Subject Categories\
> **Actor:** user in group `Subject Category`\
> **Active:** `true` → `false`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** The Subject Category is currently active.
- **Access:** User is in group `Subject Category`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Subject Categories** menu.
2. Select the record to archive (check the checkbox).
3. Click **Action** > **Archive**.
4. Click **OK** to confirm.

## Post-Condition

- The record is archived and no longer appears in the default list view.
- Archived Subject Categories cannot be selected in new records that reference a Subject
  Category.
- Records that already use this Subject Category can still be viewed.
