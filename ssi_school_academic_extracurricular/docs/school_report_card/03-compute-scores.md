# Compute Scores of School Report Card

> **Module:** `ssi_school_academic_extracurricular`\
> **Extends:** ssi_school_academic — model `school_report_card`, action `03-compute-scores`

## Additional Pre-Condition

- **Data:** The student of the report card has at least one extracurricular
  participation in the same Academic Term as the report card, with a status of **Open**
  or **Done** and a **Predicate** filled in by the coach (see the **Extracurricular
  Participant** instructions of `ssi_school_extracurricular`). A participation that is
  still in **Draft**, was **Cancelled**, or has no Predicate is not read.
- **Record:** The **Extracurricular** tab of the report card is empty. When the tab
  already has a line, it is left as it is.
- **Module:** `ssi_school_academic_extracurricular` is installed.

## Additional Post-Condition

- The **Extracurricular** tab shows one line per participation read, ordered by the name
  of the activity. This is not a Flow step; it happens as a side effect of the existing
  Compute Scores action.
- The **Activity** of a line is the name of the extracurricular activity.
- The **Description** of a line is a sentence made from the Predicate and the name of
  the activity, for example **Very good in joining the Pramuka activity** (in
  Indonesian, **Sangat baik dalam mengikuti kegiatan Pramuka**). The sentence of each
  Predicate is **Very good**, **Good**, **Fair** or **Poor**.
- When the coach wrote a **Coach Note** on the participation, it follows the sentence,
  for example **Good in joining the Pramuka activity. Active**.
- Participations of another Academic Term are not shown.
- Clicking **Compute Scores** again does not add the lines a second time. A line typed
  by hand in the tab is kept, and no line is added next to it.
