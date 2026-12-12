# Create Teaching Assignment Amendment

> **Module:** `ssi_school_academic_operating_unit`\
> **Extends:** ssi_school_academic — model `school_teaching_assignment_amendment`, action
> `01-create`

## Additional Pre-Condition

- **Access:** The user is a member of the **Operating Unit / Multiple Operating Units**
  group (`operating_unit.group_multi_operating_unit`). Without this group the Operating
  Unit field described below is not rendered on the form — there is no error message,
  the field simply does not appear.
- **Module:** `ssi_school_academic_operating_unit` is installed.

## Additional Fields

When this module is installed, the create form gains one field, shown only to users in
the **Operating Unit / Multiple Operating Units** group
(`operating_unit.group_multi_operating_unit`):

- **Operating Unit**: The operating units of the amendment. Displayed after the
  **Teaching Assignment** field. It is read-only: it always shows the operating units of
  the teaching assignment that is selected, and it changes by itself when the operating
  units of that assignment change. It stays empty when the assignment has no operating
  unit. The lines of the amendment have no operating unit of their own; they follow the
  amendment.

## Modified — Record Visibility

- The teaching assignment amendments list is filtered by operating unit (record rule). A
  user only sees the amendments whose teaching assignment has no operating unit, or has
  at least one of the operating units assigned to that user. This is not a Flow step.
