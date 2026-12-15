# Refill Learning Objective of School Report Card

> **Module:** `ssi_school_academic`\
> **Model:** `school_report_card`\
> **Menu:** School > Classroom > Report Cards\
> **Actor:** user in group `User`\
> **State:** `draft` (unchanged)\
> **Requires:** `02-generate-lines`

## Pre-Condition

- **Record:** Status is **Draft**, and the report card has lines.
- **Data:** The score sheets of the subjects for the same Academic Term have the columns
  of their daily tests and assignments locked, and those tests and assignments have
  learning objectives chosen (`09-choose-objectives` of the score sheet).
- **Config:** An active `policy.template` for this model grants
  `refill_learning_objective_ok` for state `draft` to the actor's group.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Classroom > Report Cards** menu.
2. Open the record to refill.
3. Click the **Refill Learning Objective** button.
4. Click **OK** on the confirmation dialog.
5. Open the **Subjects** tab.

## Post-Condition

- The **Learning Objective Achievement** of every line is replaced by sentences built
  from the learning objectives of the daily tests and assignments the student was scored
  for. The text typed by hand is overwritten.
- The score of a learning objective is the average of the scores of the locked, scored
  cells of the columns that carry it. The score earns a predicate from the active
  **Score Predicate** table of the grade; an objective that earns no predicate, or a
  grade without an active table, is left out.
- The description of each objective is tidied before it is used: spaces and line breaks
  become one space, one dot at the end is dropped and the first letter is lower case,
  except for an acronym (such as PAUD) and the words Tuhan and Allah.
- The objectives are grouped by predicate, from the highest **Minimum Score**. Each
  group whose predicate is not marked **Needs Improvement** gives one sentence, such as
  "The student is already very good in X and Y." (the predicate Description, in lower
  case, or the predicate code when the Description is empty). The groups whose predicate
  is marked **Needs Improvement** give one last sentence together, "The student still
  needs improvement in Z." Two objectives are joined by "and", three or more by commas
  with "and" before the last. The sentences follow the language of the user who clicked
  the button.
- A subject without a scored daily test or assignment gets an empty text.
- The text stays editable by hand.
- Status stays **Draft**.
