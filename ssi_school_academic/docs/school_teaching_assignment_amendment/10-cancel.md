# Cancel School Teaching Assignment Amendment

> **Module:** `ssi_school_academic`
>
> **Model:** `school_teaching_assignment_amendment`
>
> **Menu:** School > Configuration > Subject & Scoring > Teaching Assignment Amendments
>
> **Actor:** user in group `Validator` (School Teaching Assignment Amendment)
>
> **State:** `draft` | `confirm` | `reject` → `cancel`
>
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**, **Waiting for Approval**, or **Rejected**. Once the
  amendment reaches **Done**, it is terminal and can no longer be cancelled.
- **Config:** An active `policy.template` grants `cancel_ok` for that state to the
  actor's group.
- **Access:** User is in group `Validator` (School Teaching Assignment Amendment).

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teaching Assignment
   Amendments** menu.
2. Open the record to cancel.
3. Click the **Cancel** button.
4. In the wizard that appears, select the **Cancellation Reason**.
5. Click **Confirm**.
6. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Cancelled**.
- No line of the Teaching Assignment has been changed -- a cancelled amendment never
  applies.
