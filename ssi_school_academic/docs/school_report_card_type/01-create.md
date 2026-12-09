# Create Report Card Type

> **Module:** `ssi_school_academic`\
> **Model:** `school_report_card_type`\
> **Menu:** School > Configuration > Subject & Scoring > Report Card Types\
> **Actor:** user in group `Report Card Type`

## Pre-Condition

- **Data:** The **Score Components** used by the report card already exist, because a
  report card type can only average or weight existing components.
- **Access:** User is in group `Report Card Type`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Report Card Types** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Name** _(required)_: Enter the name of the report card type (e.g. "Mid-Term").
   - **Code** _(required)_: Enter a unique code identifying this type, or enter **/** if
     you do not need a unique identifier.
   - **Term Type** _(required)_: Select **Mid-Term** or **Final**.
   - **Auto-Create on Enrollment Open**: Check it so that a draft report card of this
     type is created for every enrollment that has a homeroom when the enrollment is
     opened. Leave it unchecked to create the report cards by hand.
   - **Applicable Schools**: Optionally select the schools whose enrollments get the
     draft report card. Leave it empty to apply to all schools. Shown only when
     **Auto-Create on Enrollment Open** is checked.
   - **Applicable Grades**: Optionally select the grades whose enrollments get the draft
     report card. Leave it empty to apply to all grades. Shown only when **Auto-Create
     on Enrollment Open** is checked.
4. On the **Calculation** tab, set how the final score is calculated:
   - **Averaged Components**: Select the components whose scores are averaged (e.g. "UH
     1" and "Tugas 1").
   - **Average Weight (%)**: Enter the weight, in percent, of that average.
   - **Rounding Threshold** _(required)_: Defaults to **0.56**. A final score whose
     decimal part reaches this value is rounded up.
5. Still on the **Calculation** tab, click **Add a line** for every other component and
   fill in the line:
   - **Component** _(required)_: Select the component (e.g. "PTS").
   - **Weight (%)** _(required)_: Enter the weight, in percent, of the component.
6. Optionally, on the **Display** tab, click **Add a line** under **Printed Columns**
   for every score component column printed on the Mid-Term report card (at most four),
   and fill in the line:
   - **Component** _(required)_: Select the component (e.g. "UH 1"). A component can be
     printed once per report card type.
   - **Print Title**: Enter the title printed above the column (e.g. "SUM1"). Leave it
     empty to print the name of the component.
   - **Sequence**: Drag the handle of the line to set its position among the columns.
7. Click **Save**.

## Post-Condition

- A new Report Card Type record is created and active.
- When **Auto-Create on Enrollment Open** is checked, opening an enrollment that has a
  homeroom and matches the **Applicable Schools** and **Applicable Grades** (empty means
  all) creates a draft report card of this type for it, with one line per subject of the
  grade and no score, and cancelling the enrollment cancels that report card while it is
  still draft. An enrollment without a homeroom gets none, and a type that already has a
  live report card for the enrollment does not get a second one.
- The Mid-Term report card of this type prints exactly the **Printed Columns** lines, in
  order, plus the final score.
- Saving is rejected with an error message when the average weight plus the line weights
  do not total 100%, when a component is both averaged and weighted (or weighted on two
  lines), when an average weight is set without averaged components, when the rounding
  threshold is not between 0 and 1, when more than four printed columns are set, or when
  a component is printed on two columns.
