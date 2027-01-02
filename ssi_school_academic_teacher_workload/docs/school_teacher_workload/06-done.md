# Finish Teacher Workload

> **Module:** `ssi_school_academic_teacher_workload`\
> **Model:** `school_teacher_workload`\
> **Menu:** School > Configuration > Subject & Scoring > Teacher Workloads\
> **Actor:** user in group `User` (School Teacher Workload)\
> **State:** `open` → `done`\
> **Requires:** `04-approve`

## Pre-Condition

- **Record:** Status is **On Progress**.
- **Config:** An active `policy.template` grants `done_ok` for state `open` to the group
  of the actor.
- **Access:** User is in group `User` (School Teacher Workload) and in a data ownership
  group such as `All` to see records of other users.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teacher Workloads** menu.
2. Open the teacher workload.
3. Click the **Done** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Done**, shown on the statusbar.
- The realization is frozen: **Recompute Realization** is not shown.
