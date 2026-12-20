# Compute Scores of School Report Card

> **Module:** `ssi_school_academic_health`\
> **Extends:** ssi_school_academic — model `school_report_card`, action `03-compute-scores`

## Additional Pre-Condition

- **Config:** The **Report Card Type** of the report card has **Show Health Data**
  ticked (see the **Edit Report Card Type** instructions of this module). A report card
  of a type that leaves it off is not changed in any way, and its **Health** tab is
  hidden.
- **Data:** The student of the report card has at least one health examination that is
  **Done** in the same Academic Term as the report card (see the **Student Health
  Examination** instructions of `ssi_school_health_examination`). An examination in
  **Draft**, **Confirm**, or **Cancelled**, and an examination of another Academic Term,
  is not read.
- **Record:** The **Health** tab of the report card is empty. When the tab already has a
  line, it is left as it is, and so is the **Health Note**.
- **Module:** `ssi_school_academic_health` is installed.

## Additional Post-Condition

- The **Health** tab shows one line per score of the latest **Done** examination of the
  student in the Academic Term of the report card. When there are several, the one with
  the newest date is read. This is not a Flow step; it happens as a side effect of the
  existing Compute Scores action.
- A line of a choice aspect, for example **Teeth**, shows the **Aspect** and the chosen
  **Value**. A line of a numeric aspect, for example **Weight**, shows the **Aspect**,
  the **Number**, and its **Unit Label**. The lines are ordered by the sequence of the
  aspect.
- The **Health Note** shows the note of the examination.
- The lines and the note are copies; changing the examination later does not change
  them.
- A student without a **Done** examination in the term gets no line and no note.
- The actor does not need a health group: the section follows the access to the report
  card, not the access to the health examination. A user who may not read the report
  card does not read its health lines either.
- Clicking **Compute Scores** again does not add the lines a second time. A line or a
  note edited by hand while the report card is in **Draft** is kept.
