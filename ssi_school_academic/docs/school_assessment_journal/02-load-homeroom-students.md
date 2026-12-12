# Load Homeroom Students into School Assessment Journal

> **Module:** `ssi_school_academic`\
> **Model:** `school_assessment_journal`\
> **Menu:** School > Classroom > Assessment Journals\
> **Actor:** user in group `User`\
> **State:** `draft` (unchanged)\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Data:** The homeroom has **Open** enrollments.
- **Config:** An active `policy.template` for this model grants `load_student_ok` for
  state `draft` to the actor's group.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Classroom > Assessment Journals** menu.
2. Open the record to fill.
3. Click the **Load Homeroom Students** button.
4. Click **OK** on the confirmation dialog.
5. Open the **Students** tab.

## Post-Condition

- One line is added per **Open** enrollment of the homeroom that has no line yet. The
  **Note Type** of a new line is **Achievement** and its **Date** is the start date of
  the journal.
- A line that already exists, with the note already typed, is kept. Clicking the button
  again adds no duplicate line.
- Status stays **Draft**.
