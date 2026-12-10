# Generate Lines of School Co-Curricular Assessment

> **Module:** `ssi_school_academic`\
> **Model:** `school_co_curricular_assessment`\
> **Menu:** School > Classroom > Co-Curricular Assessments\
> **Actor:** user in group `User`\
> **State:** `draft` (unchanged)\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Data:** At least one active **Co-Curricular Dimension** exists, and the homeroom has
  **Open** enrollments.
- **Config:** An active `policy.template` for this model grants `generate_lines_ok` for
  state `draft` to the actor's group.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Classroom > Co-Curricular Assessments** menu.
2. Open the record to fill.
3. Click the **Generate Lines** button.
4. Click **OK** on the confirmation dialog.
5. Open the **Dimensions** tab.
6. Open the **Scores** tab.

## Post-Condition

- Every dimension line is replaced by new lines: one line per active dimension, in the
  order of the **Sequence** of the dimension. The **Description** of each line is empty,
  ready to be written.
- Every score line is replaced by new lines: one line per open enrollment of the
  homeroom and per dimension. The **Predicate** of each line is empty, ready to be
  chosen.
- Every student row is replaced by new rows: one row per open enrollment of the
  homeroom, ready to receive the activity photos (see `09-fill-activity-photos`).
- Status stays **Draft**.
