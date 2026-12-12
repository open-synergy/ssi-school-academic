# Confirm School Assessment Journal

> **Module:** `ssi_school_academic`\
> **Model:** `school_assessment_journal`\
> **Menu:** School > Classroom > Assessment Journals\
> **Actor:** user in group `User`\
> **State:** `draft` → `confirm`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Data:** Every line of the **Achievement** note type has a **Learning Objective**.
  Lines of the **Character** and **Special** note types need none.
- **Config:** An active `policy.template` for this model grants `confirm_ok` for state
  `draft` to the actor's group.
- **Config:** An active `approval.template` for this model matches this record and has
  at least one approver level.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Classroom > Assessment Journals** menu.
2. Open the record to confirm.
3. Click the **Confirm** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Waiting for Approval**, shown on the statusbar.
- Approval records are created for each approver level defined by the approval template.
- The header and the lines can no longer be changed.
- Confirming is rejected with an error when an **Achievement** line has no **Learning
  Objective**.
