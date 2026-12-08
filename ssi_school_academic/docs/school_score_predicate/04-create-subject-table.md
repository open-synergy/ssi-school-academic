# Create Subject Predicate Table

> **Module:** `ssi_school_academic`\
> **Model:** `school_score_predicate`\
> **Menu:** School > Configuration > Subject & Scoring > Score Predicates\
> **Actor:** user in group `Score Predicate`\
> **Requires:** `01-create`

## Pre-Condition

- **Access:** User is in group `Score Predicate`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Score Predicates** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Name** _(required)_: Enter the name of the table (e.g. "Special Predicate").
   - **Code** _(required)_: Enter a unique code identifying this table, or enter **/**
     if you do not need a unique identifier.
   - **Usage** _(required)_: Select **Special**. A Special table is chosen by a Subject
     and never by a Grade.
4. On the **Predicate Lines** tab, click **Add a line** and fill in the line:
   - **Predicate** _(required)_: Enter the predicate code (e.g. "BSB").
   - **Description**: Enter the meaning of the predicate.
   - **Minimum Score** _(required)_: Enter the lowest score, from 0 to 100, that earns
     the predicate.
5. Click **Save**.

## Post-Condition

- A new Score Predicate record is created and active, with the usage **Special**.
- The table needs no Applicable Grades. It never takes part in the one active table per
  Grade rule, and it is not found when a score is matched to the predicate of a Grade.
- The table can now be selected in the **Predicate Table** field of a Subject (see
  `docs/school_subject/04-set-direct-input.md`).
