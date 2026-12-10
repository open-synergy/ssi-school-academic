# Fill Activity Photos of School Co-Curricular Assessment

> **Module:** `ssi_school_academic`\
> **Model:** `school_co_curricular_assessment`\
> **Menu:** School > Classroom > Co-Curricular Assessments\
> **Actor:** user in group `User`\
> **State:** `draft` (unchanged)\
> **Requires:** `02-generate-lines`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Data:** The assessment has one student row per open enrollment of the homeroom, made
  by `02-generate-lines`.
- **Config:** A report card type of the term type of the assessment, that applies to the
  grade of the homeroom, has **Activity Photo Slots** above 0.
- **Access:** User is in group `User`, and is the **Responsible** of the assessment or
  the homeroom teacher of its homeroom.

## Flow

1. Open the **School > Classroom > Co-Curricular Assessments** menu.
2. Open the record to fill.
3. Click the **Edit** button.
4. Open the **Activity Photos** tab.
5. Click the row of the student. The row opens in a dialog.
6. In the dialog, click **Add a line** and fill in the line in the dialog that opens:
   - **Name** _(required)_: Enter the name of the photo.
   - **Caption**: Enter the caption printed under the photo.
   - **Photo**: Upload the picture file.
7. Click **Save & Close**.
8. Click **Save** in the student row dialog.
9. Click the **Save** button.

## Post-Condition

- The photos, each with its caption, are kept on the student row, up to the highest
  **Activity Photo Slots** of the report card types of the term type and the grade.
- Saving more photos than the slots is rejected with an error message.
- The **Activity Photos** tab is hidden when the slots are 0.
- Status stays **Draft**; once the status is no longer **Draft**, the student rows
  cannot be changed.
- When the assessment is approved, the photos of each student are copied to the
  co-curricular line of the report card of that student, up to the slots of the type of
  the report card. A student without photos gets a line without photos.
- Generating the lines again replaces the student rows, so the photos are removed.
