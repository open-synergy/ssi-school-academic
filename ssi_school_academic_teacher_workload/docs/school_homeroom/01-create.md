# Create Homeroom

> **Module:** `ssi_school_academic_teacher_workload`\
> **Extends:** ssi_school — model `school_homeroom`, action `01-create`

## Additional Fields

- **Homeroom Teacher Weekly Hours**: Number of lesson hours (JP) per week credited to
  the homeroom teacher. It is 0 by default, must not be negative, and may be changed
  while the homeroom is **Draft** or **On Progress**. The teacher workload counts it as
  another duty.
