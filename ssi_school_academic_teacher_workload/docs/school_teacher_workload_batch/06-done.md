# Finish Teacher Workload Batch

> **Module:** `ssi_school_academic_teacher_workload`\
> **Model:** `school_teacher_workload_batch`\
> **Menu:** School > Configuration > Subject & Scoring > Teacher Workload Batches\
> **Actor:** user in group `User` (School Teacher Workload Batch)\
> **State:** `open` → `done`\
> **Requires:** `05-approve`

## Pre-Condition

- **Record:** Status is **On Progress**.
- **Config:** An active `policy.template` grants `done_ok` for state `open` to the group
  of the actor.
- **Access:** User is in group `User` (School Teacher Workload Batch) and in a data
  ownership group such as `All` to see records of other users.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teacher Workload Batches**
   menu.
2. Open the batch.
3. Click the **Done** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Done**.
- The workloads of the batch that are **On Progress** change to **Done**.
