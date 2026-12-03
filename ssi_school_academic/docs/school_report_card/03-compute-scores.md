# Compute Scores of School Report Card

> **Module:** `ssi_school_academic`\
> **Model:** `school_report_card`\
> **Menu:** School > Classroom > Report Cards\
> **Actor:** user in group `User`\
> **State:** `draft` (unchanged)\
> **Requires:** `02-generate-lines`

## Pre-Condition

- **Record:** Status is **Draft**, and the report card has lines.
- **Data:** The score sheets of the subjects for the same Academic Term have their
  columns locked (`10-lock-column` of the score sheet). A sheet does not need to be
  **Done**, and a **Cancelled** sheet is not read.
- **Data:** Optional: the co-curricular assessments of the homeroom for the term type of
  the report card are **Done** (`04-approve` of the school co-curricular assessment).
  Only an assessment that is **Done** is read; one in any other status is ignored.
- **Config:** An active `policy.template` for this model grants `compute_scores_ok` for
  state `draft` to the actor's group.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Classroom > Report Cards** menu.
2. Open the record to compute.
3. Click the **Compute Scores** button.
4. Click **OK** on the confirmation dialog.
5. Open the **Subjects** tab.
6. Open the **Co-Curricular** tab.

## Post-Condition

- The **Final Score** of every line is computed again from the locked columns of the
  score sheets. A column that is not locked does not count, so a **Mid-Term** report
  card can be computed before the final exam is locked.
- The score of each component is copied to the line. The print reads this copy, so it
  does not change when a score sheet is unlocked or cancelled afterwards.
- A score of 0 that was entered counts in the average; a score that was left empty does
  not.
- A line whose subject has no entered score at all shows **-** as its Final Score and
  has no Predicate; the line stays on the report card.
- The **Predicate** of every other line follows its Final Score.
- The **Learning Objective Achievement** of a line is filled with the sentences about
  the learning objectives of the scored daily tests and assignments (one sentence per
  predicate, the predicates marked **Needs Improvement** in one last sentence; see
  `09-refill-learning-objective`) only when it is empty. A text that is already there,
  typed by hand or filled before, is kept; use `09-refill-learning-objective` to
  overwrite it.
- Status stays **Draft**.
- The **Co-Curricular** tab is filled only when it is empty; a tab that already has a
  line is kept, so a text corrected by hand stays. Delete the lines of the tab to fill
  it again.
- One line is written for each co-curricular assessment of the homeroom that is **Done**
  and has the term type of the Report Card Type. The **Theme** is _theme: title_ of the
  co-curricular module, and the **Description** is one sentence about the student, built
  from the predicates the student got: the dimensions are grouped by predicate in the
  order **Very Good**, **Good**, **Fair**, **Poor**, and each dimension is written with
  the description of the assessment (or its name when there is no description), for
  example _Student Ana is very good at A, is good at B and is fairly capable at C._ A
  student without any predicate in the assessment gets _Student Ana has not received a
  co-curricular assessment yet._
- A co-curricular assessment that becomes **Done** after the report card was made has
  already added its line to a **Draft** report card (`04-approve` of the school
  co-curricular assessment). Such a tab already has a line, so **Compute Scores** keeps
  it and does not write a second one.
- An assessment of the **Mid-Term** term type is not read by a **Final** report card and
  the other way around.
- Without any assessment that fits, the tab gets one line with the **Theme** **-** and
  the sentence _Student Ana has not received a co-curricular assessment yet._
