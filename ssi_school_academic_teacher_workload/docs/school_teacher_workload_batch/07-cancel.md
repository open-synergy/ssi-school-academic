# Cancel Teacher Workload Batch

> **Module:** `ssi_school_academic_teacher_workload`\
> **Model:** `school_teacher_workload_batch`\
> **Menu:** School > Configuration > Subject & Scoring > Teacher Workload Batches\
> **Actor:** user in group `Validator` (School Teacher Workload Batch)\
> **State:** `draft` | `confirm` | `reject` | `open` → `cancel`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**, **Waiting for Approval**, **Rejected** or **On
  Progress**, and no workload of the batch is **Done**.
- **Config:** An active `policy.template` grants `cancel_ok` for state
  `the current state` to the group of the actor.
- **Data:** A **Cancellation Reason** that can be used for this model exists.
- **Access:** User is in group `Validator` (School Teacher Workload Batch) and in a data
  ownership group such as `All` to see records of other users.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teacher Workload Batches**
   menu.
2. Open the batch.
3. Click the **Cancel** button.
4. In the wizard that appears, select the **Cancellation Reason**.
5. Click **Confirm**.
6. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Cancelled**.
- Every workload of the batch is cancelled with the same reason.
- The action is rejected when a workload of the batch is **Done**.
