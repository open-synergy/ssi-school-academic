# Start Subject Class Group

> **Module:** `ssi_school_academic`\
> **Model:** `school_study_group`\
> **Menu:** School > Configuration > Subject & Scoring > Subject Class Groups\
> **Actor:** user in group `User` (Subject Class Group)\
> **State:** `draft` → `open`

## Pre-Condition

- **Record:** Status is **Draft** and the number of members is not more than
  **Capacity**.
- **Config:** An active `policy.template` for this model grants `open_ok` for state
  `draft` to the actor's group.
- **Access:** User is in group `User` (Subject Class Group).

## Flow

1. Open the **School > Configuration > Subject & Scoring > Subject Class Groups** menu.
2. Open the draft group.
3. Click the **Start** button and confirm the dialog.

## Post-Condition

- The group is **On Progress** and gets its document number.
- **Curriculum Line** no longer changes.
