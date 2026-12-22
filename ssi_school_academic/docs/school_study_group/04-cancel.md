# Cancel Subject Class Group

> **Module:** `ssi_school_academic`\
> **Model:** `school_study_group`\
> **Menu:** School > Configuration > Subject & Scoring > Subject Class Groups\
> **Actor:** user in group `Validator` (Subject Class Group)\
> **State:** `draft` / `open` → `cancel`

## Pre-Condition

- **Record:** Status is **Draft** or **On Progress** and every score sheet of the group
  is **Draft** or **Cancelled**.
- **Data:** A cancel reason already exists.
- **Config:** An active `policy.template` for this model grants `cancel_ok` for state
  `draft/open` to the actor's group.
- **Access:** User is in group `Validator` (Subject Class Group).

## Flow

1. Open the **School > Configuration > Subject & Scoring > Subject Class Groups** menu.
2. Open the group.
3. Click the **Cancel** button.
4. Select the **Cancel Reason** and click **Confirm**.

## Post-Condition

- The group is **Cancelled**.
