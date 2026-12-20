# Edit Report Card Type

> **Module:** `ssi_school_academic_health`\
> **Extends:** ssi_school_academic — model `school_report_card_type`, action `02-edit`

## Additional Pre-Condition

- **Record:** The Report Card Type has the **Assessment Mode** **Numeric**, because the
  **Display** tab is hidden for a **Narrative** type.
- **Module:** `ssi_school_academic_health` is installed.

## Additional Fields

When this module is installed, the **Display** tab of the form gains one field:

- **Show Health Data**: Tick it to make **Compute Scores** fill the **Health** tab of
  the report cards of this type from the health examination of the student. It is off by
  default; a type that leaves it off keeps its report cards exactly as before.

## Modified Flow

- Anchor: after Flow step 4 (change the **Rounding Threshold**), before **Save**.
  1. Open the **Display** tab.
  2. Tick **Show Health Data**.

## Additional Post-Condition

- The type shows **Show Health Data** ticked after the record is saved. The report cards
  of the type show a **Health** tab, which **Compute Scores** fills (see the **Compute
  Scores of School Report Card** instructions of this module).
