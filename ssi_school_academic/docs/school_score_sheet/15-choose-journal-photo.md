# Choose Journal Photo of School Score Sheet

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
- **Data:** An assessment journal that is not cancelled has a line with a photo for the
  student, with a **Learning Objective** of the subject and of the academic term of the
  sheet.
- **Config:** A report card type that applies to the grade of the class has **Activity
  Photo Slots** above 0.
- **Access:** User is in group `User`. Any teacher of the subject can choose the photos,
  also one who does not keep the journal.

## Flow

1. Open the **School > Classroom > Score Sheets** menu.
2. Open the record to fill.
3. Click the **Edit** button.
4. Open the **Students** tab.
5. Click the row of the student. The row opens in a dialog.
6. In the dialog, select the photo in **Journal Photos**. Only the photos of the journal
   lines of this student are offered.
7. Click **Save** in the student row dialog.
8. Click the **Save** button.

## Post-Condition

- The chosen photos are kept on the student row, without being uploaded again.
- A journal photo counts in the **Activity Photo Slots** together with the uploaded
  photos (see `13-fill-activity-photos`); choosing more photos than the slots is
  rejected with an error message.
- A photo that is not a photo of a journal line of this student is rejected with an
  error message.
- Status stays **Draft**.
- The chosen photos are copied to the line of the subject on the report card of the
  student when **Compute Scores** runs on that report card, after the uploaded photos
  and up to the slots of its type.
