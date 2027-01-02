# Print Weekly Report of School Assessment Journal

> **Module:** `ssi_school_academic`\
> **Model:** `school_assessment_journal`\
> **Menu:** School > Classroom > Assessment Journals\
> **Actor:** user in group `Viewer`\
> **State:** `any` (unchanged)\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** The journal exists in any status.
- **Data:** The lines hold the anecdotal notes, and the **Next Week Plan & Follow-up**
  of the journal is typed.
- **Access:** User is in group `Viewer` of the journal.

## Flow

1. Open the **School > Classroom > Assessment Journals** menu.
2. Open the record to print.
3. Click the **Print** button in the toolbar.
4. Select **Weekly Report**.
5. Open the downloaded PDF file.

## Post-Condition

- A PDF file is downloaded. It shows the homeroom, the topic, the dates and the homeroom
  teacher, then one row per line with the student, the note type, the learning
  objective, the anecdotal note and the photo caption, and the **Next Week Plan &
  Follow-up** text.
- When **KPIL-Style Assessment** is enabled on the school of the homeroom, the PDF shows
  the same document header and **Next Week Plan & Follow-up** text, but instead of the
  table it shows one block per student, sorted by name, with the name of the student and
  the anecdotal notes with their dates, oldest first. The note type, the learning
  objective, the indicator, the achievement level and the photo caption are not printed.
- The status of the journal does not change.
