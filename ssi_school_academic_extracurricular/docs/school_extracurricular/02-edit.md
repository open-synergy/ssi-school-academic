# Edit Extracurricular

> **Module:** `ssi_school_academic_extracurricular`\
> **Extends:** ssi_school_extracurricular — model `school_extracurricular`, action `02-edit`

## Additional Pre-Condition

- **Config:** At least one predicate table with the usage **Special** exists (see the
  **Score Predicates** instructions of `ssi_school_academic`). Tables with the usage
  **Grade** are not offered.
- **Module:** `ssi_school_academic_extracurricular` is installed.

## Additional Fields

When this module is installed, the form of the extracurricular activity gains two
fields:

- **Letter Grade**: Tick it to assess the participants of this activity with a letter
  grade and one grade per sub-criterion. It is off by default; an activity that leaves
  it off keeps the four-level **Predicate** and is not changed in any way.
- **Letter Grade Table** _(required when Letter Grade is ticked)_: The predicate table
  that gives the letter grades of this activity. It is shown only when **Letter Grade**
  is ticked, and it offers only the tables with the usage **Special**.

## Modified Flow

- Anchor: after Flow step 3 (change the required fields), once the form is editable and
  **Letter Grade** is ticked, a **Sub-Criteria** tab appears next to **Note**.
  1. Open the **Sub-Criteria** tab.
  2. Click **Add a line**.
  3. Fill in the **Sub-Criterion** name, for example **Speaking**, and click **Save** on
     the row. Repeat for each sub-criterion of the activity; use the handle at the start
     of the row to set their order.

## Additional Validation

- Saving fails when **Letter Grade** is ticked and no **Letter Grade Table** is chosen.

## Additional Post-Condition

- The activity shows the chosen **Letter Grade Table** and its **Sub-Criteria** after
  the record is saved. The participants of the activity are then assessed with a letter
  grade (see the **Assess Extracurricular Participants** instructions).
