# Edit Curriculum Standard

> **Module:** `ssi_school_academic`\
> **Model:** `school_curriculum_standard`\
> **Menu:** School > Configuration > Subject & Scoring > Curriculum Standards\
> **Actor:** user in group `Curriculum Standard`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** The Curriculum Standard already exists and has a line.
- **Access:** User is in group `Curriculum Standard`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Curriculum Standards** menu.
2. Find and open the record to edit, then click **Edit**.
3. Change the **Name**.
4. On the **Lines** tab, click the **Intracurricular Yearly Hours** cell of the line and
   enter the new hours.
5. Click **Save**.

## Post-Condition

- The record is updated with the new values.
- The weekly hours of the lines are recomputed.
- The status of every curriculum line and grade summary that refers to this standard
  follows the new hours immediately, also for curriculums that are no longer in draft.
