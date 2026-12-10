# Fill Activity Photos of School Score Sheet

> **Module:** `ssi_school_academic`\
> **Model:** `school_score_sheet`\
> **Menu:** School > Classroom > Score Sheets\
> **Actor:** user in group `User`\
> **State:** `draft` (unchanged)\
> **Requires:** `02-generate-lines`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Data:** The sheet has one student row per open enrollment of the class, made by
  `02-generate-lines`.
- **Config:** A report card type that applies to the grade of the class has **Activity
  Photo Slots** above 0.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Classroom > Score Sheets** menu.
2. Open the record to fill.
3. Click the **Edit** button.
4. Open the **Students** tab.
5. Click the row of the student. The row opens in a dialog.
6. In the dialog, click **Add a line** and fill in the line in the dialog that opens:
   - **Name** _(required)_: Enter the name of the photo.
   - **Caption**: Enter the caption printed under the photo.
   - **Photo**: Upload the picture file.
7. Click **Save & Close**.
8. Click **Save & Close** in the student row dialog.
9. Click the **Save** button.

## Post-Condition

- The photos, each with its caption, are kept on the student row, up to the highest
  **Activity Photo Slots** of the report card types of the grade.
- Saving more photos than the slots is rejected with an error message.
- The **Students** tab is hidden when the subject is scored and the slots are 0.
- Status stays **Draft**.
- The photos are copied to the line of the subject on the report card of the student
  when **Compute Scores** runs on that report card, up to the slots of its type.
- Generating the lines again keeps the photos.
