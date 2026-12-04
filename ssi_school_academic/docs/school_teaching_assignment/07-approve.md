# Approve Teaching Assignment

> **Module:** `ssi_school_academic`\
> **Model:** `school_teaching_assignment`\
> **Menu:** School > Configuration > Subject & Scoring > Teaching Assignments\
> **Actor:** approver of the approval level\
> **State:** `confirm` → `open`\
> **Requires:** `06-confirm`

## Pre-Condition

- **Record:** Status is **Waiting for Approval**.
- **Config:** An active `policy.template` grants `approve_ok` for state `confirm`; the
  actor is an active approver of the document.
- **Access:** User is the active approver.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teaching Assignments** menu.
2. Open the assignment to approve.
3. Click the **Approve** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **On Progress**, shown on the statusbar, when every approval level
  is fulfilled.
- A document number is assigned.
- A score sheet in **Draft** status is made for every **Main** line of a teacher who has
  a user, unless the line already has a score sheet that is not cancelled. A draft score
  sheet of the same term, class and subject that exists already is given to the teacher
  instead. Each new score sheet has a line for every open enrollment of the class and
  every active score component.
- When a teacher has no user, no score sheet is made for the line and a message that
  names the line is posted on the assignment.
