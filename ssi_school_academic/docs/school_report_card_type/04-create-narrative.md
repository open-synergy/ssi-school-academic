# Create Narrative Report Card Type

> **Module:** `ssi_school_academic`\
> **Model:** `school_report_card_type`\
> **Menu:** School > Configuration > Subject & Scoring > Report Card Types\
> **Actor:** user in group `Report Card Type`\
> **State:** `—` → `active`

## Pre-Condition

- **Access:** User is in group `Report Card Type`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Report Card Types** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Name** _(required)_: Enter the name of the report card type (e.g. "Narrative
     Mid-Term").
   - **Code** _(required)_: Enter a unique code identifying this type, or enter **/** if
     you do not need a unique identifier.
   - **Term Type** _(required)_: Select **Mid-Term** or **Final**.
   - **Assessment Mode** _(required)_: Select **Narrative**.
   - **Activity Photo Slots**: Enter how many activity photos a subject line or a
     co-curricular line of the report card may hold, for example **2**. Leave it at
     **0** to turn the photos off.
4. Click **Save**.

## Post-Condition

- A new Report Card Type record is created and active, with **Assessment Mode** set to
  **Narrative**.
- The **Calculation** and **Display** tabs are hidden, and the type is saved with no
  average weight and no component weights. The weights are not required to total 100%.
- On a report card of this type, the **Final Score** and **Minimum Score** columns of
  the subject lines are hidden. The predicate and the learning objective stay.
- Changing **Assessment Mode** back to **Numeric** is rejected with an error message
  unless the weights total 100%.
- Saving is rejected with an error message when **Activity Photo Slots** is negative.
- With **Activity Photo Slots** above 0, the subject lines and the co-curricular lines
  of a report card of this type hold that many photos. They are copies of the photos
  entered on the score sheet (see `school_score_sheet/13-fill-activity-photos`) and on
  the co-curricular assessment (see
  `school_co_curricular_assessment/09-fill-activity-photos`).
