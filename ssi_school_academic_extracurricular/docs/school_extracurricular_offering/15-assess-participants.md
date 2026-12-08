# Assess Extracurricular Participants

> **Module:** `ssi_school_academic_extracurricular`\
> **Extends:** ssi_school_extracurricular — model `school_extracurricular_offering`, action
> `15-assess-participants`

## Additional Pre-Condition

- **Config:** The extracurricular activity of the Offering has **Letter Grade** ticked
  and a **Letter Grade Table** chosen (see the **Edit Extracurricular** instructions of
  this module). For any other activity the base instructions apply unchanged.
- **Module:** `ssi_school_academic_extracurricular` is installed.

## Modified Flow

- Anchor: at Flow step 6 (select the **Predicate**), the participants table of an
  Offering whose activity uses letter grades has no **Predicate** column. It shows a
  **Letter Grade** column instead.
  1. Click the **Letter Grade** cell of the Participant row to assess. The row becomes
     editable in place.
  2. Select the **Letter Grade**. Only the lines of the **Letter Grade Table** of the
     activity are offered.
- The grades of the sub-criteria are not entered in the table. Open the Participant
  (**Extracurricular Participants** menu or the row form), open the **Sub-Criteria
  Grades** tab, click **Add a line**, choose the **Sub-Criterion** and its **Letter
  Grade**, and click **Save**. Add one line for each sub-criterion to grade.

## Additional Validation

- Saving fails when the **Letter Grade** is not a line of the **Letter Grade Table** of
  the activity, when a **Sub-Criterion** belongs to another activity, or when the same
  **Sub-Criterion** is graded twice for one Participant.

## Additional Post-Condition

- The Participants tab shows the chosen **Letter Grade** on the row of the assessed
  Participant.
- The **Draft** report card of the student in the same Academic Term gets the line of
  the activity at once, with the **Letter Grade** and one grade per sub-criterion (see
  the **Compute Scores** instructions of the report card). The line is made when the
  participation is first assessed; grades changed afterwards are not copied again to a
  line that already exists.
