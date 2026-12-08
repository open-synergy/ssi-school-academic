# Enter Table Predicates of School Co-Curricular Assessment

> **Module:** `ssi_school_academic`\
> **Model:** `school_co_curricular_assessment`\
> **Menu:** School > Classroom > Co-Curricular Assessments\
> **Actor:** user in group `User`\
> **State:** `draft` (unchanged)\
> **Requires:** `02-generate-lines`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Data:** The Co-Curricular of the assessment has a **Predicate Table**, and the score
  lines exist because **Generate Lines** was run. A cell is shown only where a score
  line exists.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Classroom > Co-Curricular Assessments** menu.
2. Open the record to fill.
3. Click the **Edit** button.
4. Open the **Scores** tab. For a module with a predicate table, the tab shows one row
   per student, labelled with the student code, a dash and the student name, and one
   column per dimension.
5. In the row of the student and the column of the dimension, choose the predicate from
   the lines of the table (for example **BSB**, **BSH** or **MB**). Leave the cell empty
   for a student who is not graded in the dimension.
6. Click the **Save** button.

## Post-Condition

- The chosen table line is kept on the existing score line of the student and the
  dimension; no score line is added.
- A line of another predicate table is refused.
- Status stays **Draft**; once it is no longer **Draft**, the cells cannot be changed.
- When the assessment is done, the co-curricular sentence of the report card uses the
  description of the chosen lines, the highest minimum score first, and the lines that
  need improvement in one last clause.
