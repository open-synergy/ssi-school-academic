# Create School Co-Curricular Assessment

> **Module:** `ssi_school_academic`\
> **Model:** `school_co_curricular_assessment`\
> **Menu:** School > Classroom > Co-Curricular Assessments\
> **Actor:** user in group `User`\
> **State:** `—` → `draft`

## Pre-Condition

- **Data:** A homeroom and a **Co-Curricular** module of the same grade, academic term
  and term type already exist.
- **Config:** No other co-curricular assessment that is not cancelled exists for the
  same homeroom, term type and co-curricular module.
- **Access:** User is in group `User`. A user in group `Homeroom Teacher` reaches only
  the assessments of the homeroom the user leads.

## Flow

1. Open the **School > Classroom > Co-Curricular Assessments** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Homeroom** _(required)_: Select the open homeroom to assess. **Academic Year**,
     **Academic Term**, **Grade** and **Grade Class** are filled from the homeroom.
   - **Term Type** _(required)_: Select **Mid-Term** or **Final**. Only the report cards
     of this term type read the assessment.
   - **Co-Curricular** _(required)_: Select the module that is assessed. Only the
     modules of the grade, the academic term and the term type are offered.
   - **Date**: Defaults to today's date.
4. Click **Save**.

## Post-Condition

- A new School Co-Curricular Assessment record is created in **Draft** status.
- Saving is rejected with an error when another assessment that is not cancelled exists
  for the same homeroom, term type and co-curricular module.
