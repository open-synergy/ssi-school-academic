# Terminate Teaching Assignment

> **Module:** `ssi_school_academic`\
> **Model:** `school_teaching_assignment`\
> **Menu:** School > Configuration > Subject & Scoring > Teaching Assignments\
> **Actor:** user in group `Validator`\
> **State:** `open` → `terminate`\
> **Requires:** `07-approve`

## Pre-Condition

- **Record:** Status is **On Progress**.
- **Config:** An active `policy.template` grants `terminate_ok` for state `open` to the
  actor's group.
- **Data:** A **Termination Reason** that can be used for this model exists.
- **Access:** User is in group `Validator`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teaching Assignments** menu.
2. Open the assignment to terminate.
3. Click the **Terminate** button.
4. In the wizard that appears, select the **Reason**.
5. Click **Confirm**.
6. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Terminated**, shown on the statusbar, with the reason.
- Every score sheet in **Draft** status that is linked to a line of the assignment is
  cancelled. A score sheet that is waiting for approval, done or already cancelled is
  left as it is.
