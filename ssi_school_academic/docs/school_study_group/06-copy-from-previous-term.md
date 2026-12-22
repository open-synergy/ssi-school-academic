# Copy Subject Class Groups From Previous Term

> **Module:** `ssi_school_academic`\
> **Model:** `school_study_group`\
> **Menu:** School > Configuration > Subject & Scoring > Copy Subject Class Groups\
> **Actor:** user in group `User` (Subject Class Group)\
> **State:** `—` → `draft`

## Pre-Condition

- **Data:** A group that is **On Progress** or **Done** exists in the source term and
  the target term has open enrollments with choices.
- **Access:** User is in group `User` (Subject Class Group).

## Flow

1. Open the **School > Configuration > Subject & Scoring > Copy Subject Class Groups**
   menu.
2. Fill in the required fields:
   - **Source Term** _(required)_: Select the earlier term; its groups are offered.
   - **Target Term** _(required)_: Select another term.
   - **Subject Class Groups**: Keep the offered groups or remove some.
3. Click **Copy**.

## Post-Condition

- One draft group per source group exists in the target term, with **Previous Group**
  set.
- The same students that have a choice in the target term are members; **Result** lists
  students that are gone or new.
