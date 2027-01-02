# Recompute Realization of Teacher Workload

> **Module:** `ssi_school_academic_teacher_workload`\
> **Model:** `school_teacher_workload`\
> **Menu:** School > Configuration > Subject & Scoring > Teacher Workloads\
> **Actor:** user in group `User` (School Teacher Workload)\
> **State:** `draft` | `confirm` | `open` (unchanged)\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**, **Waiting for Approval** or **On Progress**.
- **Data:** The teaching assignments, co-curricular assessments, homerooms and
  additional duty assignments of the teacher are recorded.
- **Access:** User is in group `User` (School Teacher Workload) and in a data ownership
  group such as `All` to see records of other users.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teacher Workloads** menu.
2. Open the teacher workload.
3. Click the **Recompute Realization** button.

## Post-Condition

- The realization lines of every term are built again from the source documents, and the
  hours of the **Terms** tab are updated.
- **Has Lack**, **Has Excess** and **Over Limit** follow the new hours.
- The status does not change.
