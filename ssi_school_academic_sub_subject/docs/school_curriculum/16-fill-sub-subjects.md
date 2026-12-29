# Fill Sub Subjects of a Curriculum Line

> **Module:** `ssi_school_academic_sub_subject`\
> **Model:** `school_curriculum`\
> **Menu:** School > Configuration > Subject & Scoring > Curriculums\
> **Actor:** user in group `User`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** A draft Curriculum already has a saved line.
- **Data:** At least one **Sub Subject** of the subject of that line exists.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Curriculums** menu.
2. Find and open the curriculum.
3. On the **Lines** tab, click the **Sub Subjects** button of the line. A line that is
   not saved yet must be saved first.
4. In the dialog, click **Add a line** and fill in the line:
   - **Sub Subject** _(required)_: Select a sub subject of the subject of the line.
   - **Weekly Hours** _(required)_: Enter the weekly lesson hours (JP) of the sub
     subject, more than 0.
5. Click **Save**.

## Post-Condition

- The sub subjects are saved on the line. The total of their weekly hours is shown in
  the dialog.
- The curriculum can only be confirmed when that total equals the weekly hours of the
  line. A line with co-curricular or block hours, or of a subject chosen in groups,
  cannot have sub subjects.
