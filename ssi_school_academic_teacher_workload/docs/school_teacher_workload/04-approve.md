# Approve Teacher Workload

> **Module:** `ssi_school_academic_teacher_workload`\
> **Model:** `school_teacher_workload`\
> **Menu:** School > Configuration > Subject & Scoring > Teacher Workloads\
> **Actor:** approver of the approval level\
> **State:** `confirm` → `open`\
> **Requires:** `03-confirm`

## Pre-Condition

- **Record:** Status is **Waiting for Approval**.
- **Config:** An active `policy.template` grants `approve_ok` for state `confirm` to the
  group of the actor.
- **Access:** User is an active approver of the document.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teacher Workloads** menu.
2. Open the teacher workload.
3. Click the **Approve** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **On Progress** when every approval level is fulfilled.
- A document number is assigned.
