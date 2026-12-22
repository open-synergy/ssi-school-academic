# Finish Subject Class Group

> **Module:** `ssi_school_academic`\
> **Model:** `school_study_group`\
> **Menu:** School > Configuration > Subject & Scoring > Subject Class Groups\
> **Actor:** user in group `User` (Subject Class Group)\
> **State:** `open` → `done`

## Pre-Condition

- **Record:** Status is **On Progress**.
- **Config:** An active `policy.template` for this model grants `done_ok` for state
  `open` to the actor's group.
- **Access:** User is in group `User` (Subject Class Group).

## Flow

1. Open the **School > Configuration > Subject & Scoring > Subject Class Groups** menu.
2. Open the group that is on progress.
3. Click the **Done** button and confirm the dialog.

## Post-Condition

- The group is **Done**.
