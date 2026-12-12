# Approve School Teaching Assignment Amendment

> **Module:** `ssi_school_academic`
>
> **Model:** `school_teaching_assignment_amendment`
>
> **Menu:** School > Configuration > Subject & Scoring > Teaching Assignment Amendments
>
> **Actor:** approver on the pending approval level, in group `Validator` (School
> Teaching Assignment Amendment)
>
> **State:** `confirm` → `done`
>
> **Requires:** `04-confirm`

## Pre-Condition

- **Record:** Status is **Waiting for Approval**.
- **Record:** The Teaching Assignment is still **On Progress** and no targeted line has
  been ended since Confirm -- if one has, Approve fails and the line is named in the
  error.
- **Config:** An active `policy.template` grants `approve_ok` to the actor's group.
- **Access:** User is registered as an approver on the approval level that is currently
  **pending**. When the template uses sequential approval, only the first unapproved
  level is pending.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teaching Assignment
   Amendments** menu.
2. Open the record to approve.
3. Click the **Approve** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- If there are still pending approval levels, status remains **Waiting for Approval**
  and the next level becomes pending.
- If all approval levels are fulfilled, status changes automatically to **Done** and the
  amendment is applied, in this order: every **End Line** line marks its line as ended;
  every **Change Line** line writes the new role and weekly hours; every **Add Line**
  line creates its line in the Teaching Assignment. The weekly hours of the assignment
  are recomputed without the ended lines. The draft and rejected score sheets of an
  ended line move to the teacher of a new main line for the same homeroom and subject
  once that line belongs to an assignment that is on progress; confirmed and done score
  sheets stay with the former teacher. A draft score sheet is made for every main line
  that has none. The chatter of the Teaching Assignment receives a message summarising
  the amendment with a link back to this document. Once Done, the amendment is terminal
  and can no longer be cancelled or reverted -- to undo it, create a new amendment.

> **Note:** `school_teaching_assignment_amendment` has no manual Done button
> (`_automatically_insert_done_button` is disabled). The transition to **Done** always
> happens automatically as soon as the last approval level is fulfilled -- there is no
> `07-start.md`, `08-open.md`, or `09-finish.md` for this model.
