# Fill from Assessment Journal of School Score Sheet

> **Module:** `ssi_school_academic`\
> **Model:** `school_score_sheet`\
> **Menu:** School > Classroom > Score Sheets\
> **Actor:** user in group `User`\
> **State:** `draft` (unchanged)\
> **Requires:** `02-generate-lines`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Config:** The **Subject** of the sheet has **Direct Input** ticked (see
  `docs/school_subject/04-set-direct-input.md`).
- **Data:** The sheet has one student row per open enrollment of the class, made by
  `02-generate-lines`.
- **Data:** An assessment journal that is not cancelled has lines of the type **Learning
  Objective Achievement** for the students. Each line has a **Learning Objective** of
  the subject and of the academic term of the sheet, and an **Achievement Level**.
- **Config:** Only for the KPIL style: **KPIL-Style Assessment** is ticked on the school
  of the students, and the **Assessment Trend Thresholds** tab of the school has its
  rows (a new school starts with 1 **Emerging**, 2 **Developing** and 4 **Consistent**).
  The journal lines then need no **Achievement Level**.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Classroom > Score Sheets** menu.
2. Open the record to fill.
3. Click the **Fill from Assessment Journal** button.
4. Click **OK** in the confirmation dialog, which warns that the description and the
   predicate of every student row that has journal lines are replaced. With the KPIL
   style, only the description is replaced.
5. Open the **Students** tab to read the descriptions.

## Post-Condition

- Without the KPIL style, the **Description** of every student row that has journal
  lines is replaced by sentences built from those lines. The learning objectives and
  indicators are grouped by achievement level, from the highest minimum score, and the
  student is named by the nickname, or by the name when there is no nickname. When a
  learning objective and an indicator are noted more than once, the latest line is used.
  The description of each learning objective starts with a lower case letter and its
  spaces and line breaks are tidied, except for an acronym (such as PAUD) and the words
  Tuhan and Allah.
- Without the KPIL style, the **Predicate** of every such row is replaced by the
  achievement level that most learning objectives have in their latest journal line (the
  indicator does not count). When two levels tie, the one with the lower **Minimum
  Score** is used. A level that is not one of the predicates of the subject leaves the
  **Predicate** as it was.
- With the KPIL style, the **Description** of every student row that has journal lines
  is replaced by one paragraph per learning outcome (CP), separated by an empty line.
  How often a learning objective or indicator is noted gives it a label from the
  thresholds of the school, and each paragraph names the student followed by the items
  that are consistent, then developing, then starting to show. An item that reaches no
  threshold is left out, and a row whose items reach none keeps its description.
- With the KPIL style, the **Predicate** of every row is left as it was.
- Lines of the types **Character** and **Special Note**, lines of a cancelled journal,
  lines of another subject or another academic term, and, without the KPIL style, lines
  without an achievement level are not used.
- A student row without a usable journal line keeps its description.
- The descriptions can still be edited by hand (see `12-enter-direct-input`).
- Status stays **Draft**.
- The button is hidden unless the sheet is **Draft** and the subject is entered
  directly.
