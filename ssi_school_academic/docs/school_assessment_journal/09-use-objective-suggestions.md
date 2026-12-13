# Use Objective Suggestions of School Assessment Journal

> **Module:** `ssi_school_academic`\
> **Model:** `school_assessment_journal`\
> **Menu:** School > Classroom > Assessment Journals\
> **Actor:** user in group `User`\
> **State:** `draft` (unchanged)\
> **Requires:** `02-load-homeroom-students`

## Pre-Condition

- **Record:** Status is **Draft**. The journal has a line of a student.
- **Data:** A learning objective (TP) of the grade and the academic term of the journal
  has **Keywords** filled in its form, for example `berhitung, angka`. The keywords of
  its indicators (IKTP), on the **Indicators** tab, are optional.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Classroom > Assessment Journals** menu.
2. Open the record to fill.
3. Click the **Edit** button.
4. Open the **Students** tab.
5. Click the **Anecdotal Note** cell of the line of the student, and type the note, a
   sentence that contains a keyword of the learning objective.
6. Click **Save**.
7. Read the **Objective Suggestions** cell of the line.
8. Click the **Edit** button, click the **Learning Objective** cell of the line, and
   select the suggested learning objective. Select the **Indicator** the same way when
   the suggestion names one.
9. Click **Save**.

## Post-Condition

- The **Objective Suggestions** cell lists, one per row, the learning objectives and
  indicators of the grade and the academic term of the journal that have at least one
  keyword in the note. The row with the most matching keywords is first, and a tie is
  sorted by the code of the learning objective, then of the indicator. Each row shows
  the code, the description and the matching keywords after **Match:**, and the code of
  an indicator is written after the code of its learning objective.
- The keywords are matched as whole words or phrases, without regard to upper or lower
  case. A note that has no keyword, and an empty note, show no suggestion.
- The suggestion never fills the **Learning Objective** or the **Indicator**. They keep
  the value the teacher selected, whatever the note says.
- Status stays **Draft**.
