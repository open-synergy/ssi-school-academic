# Confirm School Teaching Assignment Amendment

> **Module:** `ssi_school_academic`
>
> **Model:** `school_teaching_assignment_amendment`
>
> **Menu:** School > Configuration > Subject & Scoring > Teaching Assignment Amendments
>
> **Actor:** user in group `User` (School Teaching Assignment Amendment)
>
> **State:** `draft` → `confirm`
>
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Record:** The Teaching Assignment is in status **On Progress**.
- **Record:** The document has at least one line.
- **Record:** Every targeted Assignment Line belongs to the Teaching Assignment and is
  not ended yet.
- **Config:** An active `policy.template` for this model grants `confirm_ok` for state
  `draft` to the actor's group.
- **Config:** An active `approval.template` for this model matches this record and has
  at least one approver level.
- **Config:** An active `sequence.template` exists for this model.
- **Access:** User is in group `User` (School Teaching Assignment Amendment).

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teaching Assignment
   Amendments** menu.
2. Open the record to confirm.
3. Click the **Confirm** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Waiting for Approval**.
- Approval records are created for each approver level defined by the approval template.
- No line of the Teaching Assignment has been changed yet -- the amendment is only
  applied once the document reaches **Done**.
