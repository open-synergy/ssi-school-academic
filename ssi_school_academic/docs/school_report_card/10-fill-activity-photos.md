# Fill Activity Photos of School Report Card

> **Module:** `ssi_school_academic`\
> **Model:** `school_report_card`\
> **Menu:** School > Classroom > Report Cards\
> **Actor:** user in group `User`\
> **State:** `draft` (unchanged)

## Pre-Condition

- **Record:** Status is **Draft**, and the report card has at least one line in the
  **Co-Curricular** tab.
- **Config:** The **Report Card Type** of the report card has **Activity Photo Slots**
  above 0.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Classroom > Report Cards** menu.
2. Open the record to fill.
3. Open the **Co-Curricular** tab.
4. Click the **Activity Photos** button at the end of the line.
5. In the **Activity Photos** dialog, click **Add a line**, click **Create** in the
   dialog that opens, and fill in the line:
   - **Name** _(required)_: Enter the name of the photo.
   - **Caption**: Enter the caption printed under the photo.
   - **Photo**: Upload the picture file.
6. Click **Save & Close**.
7. Click **Save** in the **Activity Photos** dialog.

## Post-Condition

- The photos, each with its caption, are kept on the co-curricular line, up to the
  **Activity Photo Slots** of the report card type.
- Saving more photos than the slots is rejected with an error message.
- The photos that may be printed are all the photos of the line while the report card
  type has activity photo slots, and none when the slots are 0.
- The **Activity Photos** button is hidden on every line when the report card type has
  no activity photo slots.
- The photos of the subject lines are not filled here: they are copies of the photos of
  the score sheet (see `docs/school_score_sheet/13-fill-activity-photos.md`), made when
  **Compute Scores** runs.
- Status stays **Draft**.
