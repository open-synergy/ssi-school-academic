# Compute Scores of School Report Card

> **Module:** `ssi_school_academic_extracurricular`\
> **Extends:** ssi_school_academic — model `school_report_card`, action `03-compute-scores`

## Additional Pre-Condition

- **Data:** The student of the report card has at least one extracurricular
  participation in the same Academic Term as the report card, with a status of **Open**
  or **Done** and a **Predicate** or **Letter Grade** filled in by the coach (see the
  **Extracurricular Participant** instructions of `ssi_school_extracurricular`). A
  participation that is still in **Draft**, was **Cancelled**, or has neither a
  Predicate nor a Letter Grade is not read.
- **Record:** The **Extracurricular** tab of the report card is empty. When the tab
  already has a line, it is left as it is. A line may already be there without this
  action: it is added by itself when the coach fills in the **Predicate** of a
  participation while the report card is in **Draft** (see the Post-Condition).
- **Module:** `ssi_school_academic_extracurricular` is installed.

## Additional Post-Condition

- The **Extracurricular** tab shows one line per participation read, ordered by the name
  of the activity. This is not a Flow step; it happens as a side effect of the existing
  Compute Scores action. The line of a participation can also be added before this
  action is clicked: when the coach fills in the **Predicate** of an **Open** or
  **Done** participation (or the participation becomes **Open** or **Done** with its
  Predicate already filled in), the **Draft** report card of the student in the same
  Academic Term gets its line at once. A line that already points to the participation,
  and a line typed by hand with the name of the same activity, are not added again.
- The **Activity** of a line is the name of the extracurricular activity.
- The **Description** of a line is a sentence made from the Predicate and the name of
  the activity, for example **Very good in joining the Pramuka activity** (in
  Indonesian, **Sangat baik dalam mengikuti kegiatan Pramuka**). The sentence of each
  Predicate is **Very good**, **Good**, **Fair** or **Poor**.
- When the activity uses **Letter Grade** and the coach gave the participation a
  **Letter Grade**, the line is made from it instead: the **Letter Grade** column of the
  tab shows the letter grade, the sentence takes the description of the letter grade
  (for example **Excellent in joining the Speaking Club activity**), and the form of the
  line lists one **Sub-Criterion** with its **Letter Grade** for each sub-criterion the
  coach graded. The grades are copies; changing the participation later does not change
  the line.
- When the coach wrote a **Coach Note** on the participation, it follows the sentence,
  for example **Good in joining the Pramuka activity. Active**.
- Participations of another Academic Term are not shown.
- Clicking **Compute Scores** again does not add the lines a second time. A line typed
  by hand in the tab is kept, and no line is added next to it.
