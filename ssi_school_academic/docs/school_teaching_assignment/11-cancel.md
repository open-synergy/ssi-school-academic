# Cancel Teaching Assignment

> **Module:** `ssi_school_academic`\
> **Model:** `school_teaching_assignment`\
> **Menu:** School > Configuration > Subject & Scoring > Teaching Assignments\
> **Actor:** user in group `Validator`\
> **State:** `draft` | `confirm` | `reject` → `cancel`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**, **Waiting for Approval** or **Rejected**. An
  assignment that is **On Progress** is terminated instead.
- **Config:** An active `policy.template` grants `cancel_ok` for that state to the
  actor's group.
- **Data:** A **Cancellation Reason** that can be used for this model exists.
- **Access:** User is in group `Validator`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teaching Assignments** menu.
2. Open the assignment to cancel.
3. Click the **Cancel** button.
4. In the wizard that appears, select the **Cancellation Reason**.
5. Click **Confirm**.
6. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Cancelled**, shown on the statusbar.
- A new assignment for the same teacher and term can be made by restarting this one.
