# Reset Document Number — School Teaching Assignment Amendment

> **Module:** `ssi_school_academic`
>
> **Model:** `school_teaching_assignment_amendment`
>
> **Menu:** School > Configuration > Subject & Scoring > Teaching Assignment Amendments
>
> **Actor:** user in group `Validator` (School Teaching Assignment Amendment)
>
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Config:** An active `sequence.template` exists for this model.
- **Config:** An active `policy.template` grants `manual_number_ok` for state `draft` to
  the actor's group.
- **Access:** User is in group `Validator` (School Teaching Assignment Amendment).

## Flow

1. Open the **School > Configuration > Subject & Scoring > Teaching Assignment
   Amendments** menu.
2. Open the record whose document number will be reset.
3. Click the **Reset Document Number** button (or edit the **# Document** field directly
   and change it to **/**).
4. Click **OK** on the confirmation dialog (only when the button was used).

## Post-Condition

- Document number returns to **/**.
- The record will receive an automatic number when it transitions to **Done**, according
  to the configured sequence.
