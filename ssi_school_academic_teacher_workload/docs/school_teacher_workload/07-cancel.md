# Cancel Teacher Workload

> **Module:** `ssi_school_academic_teacher_workload`\
> **Model:** `school_teacher_workload`\
> **Menu:** School > Configuration > Subject & Scoring > Teacher Workloads\
> **Actor:** user in group `Validator` (School Teacher Workload)\
> **State:** `draft` | `confirm` | `reject` | `open` → `cancel`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**, **Waiting for Approval**, **Rejected** or **On
  Progress**.
- **Config:** An active `policy.template` grants `cancel_ok` for state
  `the current state` to the group of the actor.
- **Data:** A **Cancellation Reason** that can be used for this model exists.
- **Access:** User is in group `Validator` (School Teacher Workload) and in a data
  ownership group such as `All` to see records of other users.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teacher Workloads** menu.
2. Open the teacher workload.
3. Click the **Cancel** button.
4. In the wizard that appears, select the **Cancellation Reason**.
5. Click **Confirm**.
6. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Cancelled**, shown on the statusbar.
- A new workload for the same teacher, school and year can be made.
