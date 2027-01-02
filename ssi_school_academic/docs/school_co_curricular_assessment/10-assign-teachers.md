# Assign Teachers of School Co-Curricular Assessment

> **Module:** `ssi_school_academic`\
> **Model:** `school_co_curricular_assessment`\
> **Menu:** School > Classroom > Co-Curricular Assessments\
> **Actor:** user in group `User`\
> **State:** `draft` (unchanged)\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Data:** The teachers who facilitate and coordinate the project already exist.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Classroom > Co-Curricular Assessments** menu.
2. Open the record to fill.
3. Click the **Edit** button.
4. Open the **Teachers** tab.
5. Click **Add a line** for every facilitator and for the project coordinator, and fill
   in on each line:
   - **Teacher** _(required)_: Select the teacher.
   - **Role** _(required)_: Select **Facilitator** (default) or **Project Coordinator**.
     A teacher can be both, on two lines. An assessment has only one project
     coordinator.
   - **Weekly Hours** _(required)_: Enter the teaching hours per week the teacher gives
     to the project in the term of the assessment. The number cannot be negative.
6. Click the **Save** button.

## Post-Condition

- The teacher lines are kept on the assessment with the academic term of the assessment.
- Status stays **Draft**.
- Saving is rejected with an error when the weekly hours are negative, when a teacher is
  listed twice with the same role, or when there is a second project coordinator.
- Once the status is no longer **Draft**, the lines of the **Teachers** tab cannot be
  changed.
