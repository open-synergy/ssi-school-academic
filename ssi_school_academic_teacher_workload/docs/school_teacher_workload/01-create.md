# Create Teacher Workload

> **Module:** `ssi_school_academic_teacher_workload`\
> **Model:** `school_teacher_workload`\
> **Menu:** School > Configuration > Subject & Scoring > Teacher Workloads\
> **Actor:** user in group `User` (School Teacher Workload)\
> **State:** `—` → `draft`

## Pre-Condition

- **Data:** The **Teacher**, the **School** and the **Academic Year** with its academic
  terms already exist.
- **Data:** The teacher has no workload that is not cancelled for the same school and
  academic year.
- **Access:** User is in group `User` (School Teacher Workload) and in a data ownership
  group such as `All` to see records of other users.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teacher Workloads** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Teacher** _(required)_: Select the teacher.
   - **School** _(required)_: Select the school.
   - **Academic Year** _(required)_: Select the academic year.
4. Check **Mandatory Weekly Hours**. It is filled from the School and may be changed
   while the document is draft.
5. Click **Save**.

## Post-Condition

- A new Teacher Workload is created in **Draft** status.
- The **Terms** tab lists one line for each academic term of the year.
- Saving is rejected when the teacher already has a workload that is not cancelled for
  the school and year.
