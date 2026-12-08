# Set Subject Report Card Entry

> **Module:** `ssi_school_academic`\
> **Model:** `school_subject`\
> **Menu:** School > Configuration > Subject & Scoring > Subjects\
> **Actor:** user in group `Subject`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** The Subject already exists.
- **Record:** A Score Predicate table with the usage **Special** already exists, if the
  Subject uses its own table (see
  `docs/school_score_predicate/04-create-subject-table.md`).
- **Access:** User is in group `Subject`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Subjects** menu.
2. Find and open the record to edit, then click **Edit**.
3. Open the **Report Card** tab.
4. Set the report card entry of the Subject:
   - **Predicate Table**: Select a Special Score Predicate table to use it instead of
     the table of the Grade. Leave it empty to keep using the table of the Grade.
   - **Direct Input**: Tick it when the teacher enters the predicate and the description
     directly on the report card line, without a score sheet.
5. When **Direct Input** is ticked, in **Description Templates** click **Add a line**
   and fill in the line:
   - **Predicate** _(required)_: Select a predicate of the table.
   - **Description** _(required)_: Enter the text of that predicate. Write
     **{nickname}** where the nickname of the student must appear.
6. Click **Save**.

## Post-Condition

- The record is updated with the new values.
- A Subject with **Direct Input** ticked gets no score sheet from the **Generate Score
  Sheets** wizard. Its report card lines are filled by the teacher.
- Each Predicate has at most one Description Template in a Subject, otherwise saving is
  rejected with an error message.
