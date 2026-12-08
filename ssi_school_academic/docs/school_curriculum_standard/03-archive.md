# Archive Curriculum Standard

> **Module:** `ssi_school_academic`\
> **Model:** `school_curriculum_standard`\
> **Menu:** School > Configuration > Subject & Scoring > Curriculum Standards\
> **Actor:** user in group `Curriculum Standard`\
> **Active:** `true` → `false`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** The Curriculum Standard is currently active.
- **Access:** User is in group `Curriculum Standard`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Curriculum Standards** menu.
2. Select the record to archive (check the checkbox).
3. Click **Action** > **Archive**.
4. Click **OK** to confirm.

## Post-Condition

- The record is archived and no longer appears in the default list view.
- Archived Curriculum Standards cannot be selected in new records that reference a
  Curriculum Standard.
- Curriculums that already refer to this standard keep their status comparison.
