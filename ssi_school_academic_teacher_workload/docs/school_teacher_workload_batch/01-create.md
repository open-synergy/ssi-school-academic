# Create Teacher Workload Batch

> **Module:** `ssi_school_academic_teacher_workload`\
> **Model:** `school_teacher_workload_batch`\
> **Menu:** School > Configuration > Subject & Scoring > Teacher Workload Batches\
> **Actor:** user in group `User` (School Teacher Workload Batch)\
> **State:** `—` → `draft`

## Pre-Condition

- **Data:** The **School** and the **Academic Year** already exist.
- **Data:** The school has no batch that is not cancelled for the same academic year.
- **Access:** User is in group `User` (School Teacher Workload Batch) and in a data
  ownership group such as `All` to see records of other users.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teacher Workload Batches**
   menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **School** _(required)_: Select the school.
   - **Academic Year** _(required)_: Select the academic year.
4. Optionally tick **Use Previous Mandatory Hours** to take the hours of the same
   teacher in the latest earlier year instead of the school default.
5. Click **Save**.

## Post-Condition

- A new batch is created in **Draft** status, without workloads.
- Saving is rejected when the school already has a batch that is not cancelled for the
  year.
