# Set Predicate Table of Co-Curricular

> **Module:** `ssi_school_academic`\
> **Model:** `school_co_curricular`\
> **Menu:** School > Configuration > Subject & Scoring > Co-Curriculars\
> **Actor:** user in group `Co-Curricular`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** The Co-Curricular already exists and no assessment of it holds a predicate
  of another predicate table.
- **Data:** A Score Predicate table with usage **Special** and at least one line exists
  (for example BSB, BSH and MB).
- **Access:** User is in group `Co-Curricular`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Co-Curriculars** menu.
2. Find and open the record to change, then click **Edit**.
3. In the **Predicate Table** field, select the predicate table the assessments of this
   module are filled with. Only tables with usage **Special** are offered. Leave the
   field empty to keep the four default predicates.
4. Click **Save**.

## Post-Condition

- The Co-Curricular keeps the selected **Predicate Table**.
- A co-curricular assessment of this module shows a **Scores** tab where each cell is
  chosen from the lines of the table, instead of the four default predicates.
- The co-curricular sentence of the report card is built from the description of the
  chosen table lines.
- Once an assessment of the module holds a predicate of the table, the table cannot be
  replaced by another table.
