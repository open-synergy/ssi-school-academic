# Approve School Co-Curricular Assessment

> **Module:** `ssi_school_academic`\
> **Model:** `school_co_curricular_assessment`\
> **Menu:** School > Classroom > Co-Curricular Assessments\
> **Actor:** approver of the approval level\
> **State:** `confirm` → `done`\
> **Requires:** `03-confirm`

## Pre-Condition

- **Record:** Status is **Waiting for Approval**.
- **Config:** An active `policy.template` grants `approve_ok` for state `confirm`; the
  actor is an active approver of the document.
- **Access:** User is the active approver.

## Flow

1. Open the **School > Classroom > Co-Curricular Assessments** menu.
2. Open the record to approve.
3. Click the **Approve** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Done**, shown on the statusbar, when every approval level is
  fulfilled.
- A document number is assigned.
- The assessment is read when the report cards of the same homeroom and term type
  compute their scores (`03-compute-scores` of the school report card).
- Every **Draft** report card of the same homeroom and term type gets one line in its
  **Co-Curricular** tab for this assessment, without the **Compute Scores** button. The
  line that tells that the student has no assessment yet (the **Theme** **-**) is
  removed. A line that is already there, typed by hand or written for this assessment
  before, is kept and not doubled, and a report card that is not **Draft** is not
  changed.
