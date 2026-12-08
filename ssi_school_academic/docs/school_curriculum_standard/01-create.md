# Create Curriculum Standard

> **Module:** `ssi_school_academic`\
> **Model:** `school_curriculum_standard`\
> **Menu:** School > Configuration > Subject & Scoring > Curriculum Standards\
> **Actor:** user in group `Curriculum Standard`

## Pre-Condition

- **Data:** A **Subject** and a **Grade** the subject is applicable to already exist.
- **Access:** User is in group `Curriculum Standard`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Curriculum Standards** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Name** _(required)_: Enter the name of the standard (e.g. "National Standard
     2026").
   - **Code** _(required)_: Enter a unique code identifying this standard, or enter
     **/** if you do not need a unique identifier.
4. On the **General** tab, set the header of the standard:
   - **Effective Weeks** _(required)_: Keep 36 or enter the number of effective weeks
     the standard assumes.
   - **Regulation**: Enter the reference of the regulation the standard is based on.
5. On the **Lines** tab, click **Add a line** and fill in:
   - **Subject** _(required)_: Select the subject.
   - **Grade** _(required)_: Select a grade the subject is applicable to.
   - **Category**: Select the curriculum category of the subject.
   - **Intracurricular Yearly Hours** _(required)_: Enter the intracurricular hours (JP)
     per year the standard prescribes.
   - **Co-Curricular Yearly Hours** _(required)_: Enter the co-curricular hours (JP) per
     year the standard prescribes.
6. Click **Save**.

## Post-Condition

- A new Curriculum Standard record is created and active.
- **Intracurricular Weekly Hours** and **Co-Curricular Weekly Hours** of each line are
  the yearly hours divided by **Effective Weeks**, rounded half-up to a whole number.
- Saving is rejected with an error when **Effective Weeks** is below 1, when a yearly
  hours value is negative, when a grade is not applicable to its subject, or when a
  subject is listed twice for the same grade.
