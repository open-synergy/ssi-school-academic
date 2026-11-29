# Edit Co-Curricular

> **Module:** `ssi_school_academic`\
> **Model:** `school_co_curricular`\
> **Menu:** School > Configuration > Subject & Scoring > Co-Curriculars\
> **Actor:** user in group `Co-Curricular`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** The Co-Curricular already exists.
- **Access:** User is in group `Co-Curricular`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Co-Curriculars** menu.
2. Find and open the record to edit, then click **Edit**.
3. Change the **Name**, the **Theme** and the **Term Type**.
4. Click **Save**.

## Post-Condition

- The record is updated with the new values.
- A co-curricular assessment only offers the modules of its own grade, academic term and
  term type.
