# Fill School Curriculum from Standard

> **Module:** `ssi_school_academic`\
> **Model:** `school_curriculum`\
> **Menu:** School > Configuration > Subject & Scoring > Curriculums\
> **Actor:** user in group `User`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft** and a **Curriculum Standard** is selected.
- **Data:** The Curriculum Standard has at least one line.
- **Config:** An active `policy.template` for this model grants `fill_from_standard_ok`
  for state `draft` to the actor's group.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Curriculums** menu.
2. Open the draft curriculum that has a **Curriculum Standard**.
3. Click the **Fill from Standard** button.

## Post-Condition

- One line is added on the **Lines** tab for every subject and grade of the standard
  that the curriculum did not list yet. The line copies the **Category** and both yearly
  hours of the standard line, takes **Minutes per Hour** from the grade and has **Total
  Class**
  1.
- One row is added on the **Effective Weeks per Grade** tab for every grade of the
  **Effective Weeks per Grade** tab of the standard that the curriculum did not list
  yet. The row copies the **Effective Weeks** of the standard.
- Lines and rows that were already listed are not changed, and clicking the button again
  adds nothing.
- **Effective Weeks** of the curriculum header is not copied from the standard.
- The button is not shown when the curriculum has no **Curriculum Standard** or is not
  in **Draft**.
