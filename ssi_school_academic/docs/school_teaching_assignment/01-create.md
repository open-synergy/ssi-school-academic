# Create Teaching Assignment

> **Module:** `ssi_school_academic`\
> **Model:** `school_teaching_assignment`\
> **Menu:** School > Configuration > Subject & Scoring > Teaching Assignments\
> **Actor:** user in group `User` (School Teaching Assignment)\
> **State:** `—` → `draft`

## Pre-Condition

- **Data:** The **Teacher** and the **Academic Term** the assignment is for already
  exist.
- **Data:** A **Class Group** (homeroom) that is not cancelled, or a **Subject Class
  Group**, exists in that academic term for every class the teacher teaches, and the
  **Subject** is taught in its Grade.
- **Config:** The teacher has no other teaching assignment in the same academic term.
- **Access:** User is in group `User` (School Teaching Assignment) and in a data
  ownership group such as `All` (School Teaching Assignment) to see records of other
  users.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teaching Assignments** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Teacher** _(required)_: Select the teacher.
   - **Academic Term** _(required)_: Select the academic term (one term is one
     semester). It defaults to the first term that is on progress.
4. Open the **Lines** tab.
5. Click **Add a line** for each homeroom or subject class group and subject the teacher
   teaches, and fill in the line:
   - **Class Group** or **Subject Class Group** _(required, exactly one)_: Select the
     homeroom, or the subject class group. Only those of the academic term that are not
     cancelled are offered. **Grade Class** is filled from the homeroom.
   - **Subject** _(required)_: Select the subject. Only subjects taught in the Grade of
     the homeroom are offered.
   - **Role** _(required)_: Select **Main** for the teacher who gives the scores, or
     **Assistant** for a teacher who only reads the score sheet. It defaults to
     **Main**.
   - **Weekly Hours**: Enter the number of lesson hours (JP) per week.
6. Click **Save**.

## Post-Condition

- A new Teaching Assignment record is created in **Draft** status, with its lines.
- The document number stays `/` until the assignment is approved.
- **Main Weekly Hours**, **Assistant Weekly Hours** and **Total Weekly Hours** show the
  sum of the weekly hours of the lines per role and in total.
- Saving is rejected when the teacher already has an assignment in the same academic
  term that is not **Terminated** (edit or restart that assignment instead; a
  **Terminated** assignment does not block a replacement), when the subject of the
  homeroom already has another main teacher, when the teacher already teaches the
  subject in the homeroom (lines of a **Terminated** assignment are ignored by both
  checks), when the subject is not taught in the Grade of the homeroom, or when every
  student of the homeroom takes the subject in a subject class group.
- The **Teaching Assignments** tab of the homeroom lists the line.
