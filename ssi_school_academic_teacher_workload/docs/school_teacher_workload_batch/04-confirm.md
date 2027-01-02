# Confirm Teacher Workload Batch

> **Module:** `ssi_school_academic_teacher_workload`\
> **Model:** `school_teacher_workload_batch`\
> **Menu:** School > Configuration > Subject & Scoring > Teacher Workload Batches\
> **Actor:** user in group `User` (School Teacher Workload Batch)\
> **State:** `draft` → `confirm`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Config:** An active `policy.template` grants `confirm_ok` for state `draft` to the
  group of the actor.
- **Config:** An active `approval.template` applies to the document.
- **Access:** User is in group `User` (School Teacher Workload Batch) and in a data
  ownership group such as `All` to see records of other users.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teacher Workload Batches**
   menu.
2. Open the batch.
3. Click the **Confirm** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Waiting for Approval**.
- The workloads of the batch are not changed.
