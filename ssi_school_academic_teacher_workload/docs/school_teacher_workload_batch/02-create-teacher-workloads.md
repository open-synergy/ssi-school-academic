# Create Teacher Workloads from Batch

> **Module:** `ssi_school_academic_teacher_workload`\
> **Model:** `school_teacher_workload_batch`\
> **Menu:** School > Configuration > Subject & Scoring > Teacher Workload Batches\
> **Actor:** user in group `User` (School Teacher Workload Batch)\
> **State:** `draft` (unchanged)\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Data:** The active teachers of the school have teaching assignments in the academic
  terms of the year.
- **Access:** User is in group `User` (School Teacher Workload Batch) and in a data
  ownership group such as `All` to see records of other users.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teacher Workload Batches**
   menu.
2. Open the batch.
3. Click the **Create Teacher Workloads** button.

## Post-Condition

- One Teacher Workload in **Draft** is made for every active teacher who teaches in the
  school in the year and has no workload that is not cancelled. It is listed in the
  **Teacher Workloads** tab.
- Clicking the button again does not make the same workloads twice.
