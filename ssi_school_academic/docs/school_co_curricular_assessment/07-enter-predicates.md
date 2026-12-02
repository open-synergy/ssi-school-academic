# Enter Predicates of School Co-Curricular Assessment

> **Module:** `ssi_school_academic`\
> **Model:** `school_co_curricular_assessment`\
> **Menu:** School > Classroom > Co-Curricular Assessments\
> **Actor:** user in group `User`\
> **State:** `draft` (unchanged)\
> **Requires:** `02-generate-lines`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Data:** The score lines exist, because **Generate Lines** was run. The **Scores**
  tab shows a cell only where a score line exists; an empty cell is never created by
  typing into it.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Classroom > Co-Curricular Assessments** menu.
2. Open the record to fill.
3. Click the **Edit** button.
4. Open the **Scores** tab. The tab shows one row per student, labelled with the student
   code, a dash and the student name, and one column per dimension.
5. In the row of the student and the column of the dimension, choose the **Predicate**
   (**Very Good**, **Good**, **Fair** or **Poor**). Leave the cell empty for a student
   who is not graded in the dimension.
6. Click the **Save** button.

## Post-Condition

- The chosen predicate is kept on the existing score line of the student and the
  dimension; no score line is added.
- Status stays **Draft**.
- Once the status is no longer **Draft**, the cells of the **Scores** tab cannot be
  changed.
