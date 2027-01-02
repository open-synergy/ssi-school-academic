# Recompute Realization of Teacher Workload Batch

> **Module:** `ssi_school_academic_teacher_workload`\
> **Model:** `school_teacher_workload_batch`\
> **Menu:** School > Configuration > Subject & Scoring > Teacher Workload Batches\
> **Actor:** user in group `User` (School Teacher Workload Batch)\
> **State:** `draft` | `confirm` | `open` (unchanged)\
> **Requires:** `02-create-teacher-workloads`

## Pre-Condition

- **Record:** Status is **Draft**, **Waiting for Approval** or **On Progress**.
- **Access:** User is in group `User` (School Teacher Workload Batch) and in a data
  ownership group such as `All` to see records of other users.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teacher Workload Batches**
   menu.
2. Open the batch.
3. Click the **Recompute Realization** button.

## Post-Condition

- The realization of every workload of the batch that is not done, cancelled or rejected
  is built again.
- The counts in the **Summary** tab follow the new hours.
