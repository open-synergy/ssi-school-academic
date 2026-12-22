# Create School Teaching Assignment Amendment

> **Module:** `ssi_school_academic`
>
> **Model:** `school_teaching_assignment_amendment`
>
> **Menu:** School > Configuration > Subject & Scoring > Teaching Assignment Amendments
>
> **Actor:** user in group `User` (School Teaching Assignment Amendment)
>
> **State:** `—` → `draft`

## Pre-Condition

- **Record:** A Teaching Assignment in status **On Progress** exists.
- **Data:** For a Change Line or End Line line, that Teaching Assignment has at least
  one line that is not ended. For an Add Line line, a Homeroom or Subject Class Group of
  the academic term of the assignment and a Subject taught in its grade exist.
- **Access:** User is in group `User` (School Teaching Assignment Amendment).

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teaching Assignment
   Amendments** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Teaching Assignment** _(required)_: Select the assignment that is on progress.
     Selecting it fills Teacher and Academic Term automatically.
4. **Date** is filled with today's date automatically; change it if needed.
5. Open the **Amendment Detail** tab.
6. In the **Lines** table, click **Add a line** and fill in:
   - **Operation** _(required)_: Select **Add Line** (a new line is made in the
     assignment), **Change Line** (the role and weekly hours of a line change), or **End
     Line** (a line stops counting).
   - **Assignment Line** _(required for Change Line and End Line)_: Select the line of
     the assignment. Only lines that are not ended can be chosen. **Current Role** and
     **Current Weekly Hours** show what the line has now.
   - **Class Group** or **Subject Class Group** _(one required for Add Line)_: Select
     the homeroom or the group of the new line.
   - **Subject** _(required for Add Line)_: Select the subject of the new line.
   - **Role** _(required for Add Line and Change Line)_: Select **Main** or
     **Assistant**.
   - **Weekly Hours**: Enter the weekly hours of the new line, or the new weekly hours
     of the line that is changed.
7. Optionally write a **Note** under the table.
8. Click **Save**.

## Post-Condition

- A Teaching Assignment Amendment is created with status **Draft**, shown on the
  statusbar.
- The **Confirm** button is available in the header.
- The Teaching Assignment and its lines are unchanged; the lines change only when the
  amendment reaches **Done**.
