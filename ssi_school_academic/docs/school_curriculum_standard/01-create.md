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
     the standard assumes. It applies to every grade that is not listed on the
     **Effective Weeks per Grade** tab.
   - **Regulation**: Enter the reference of the regulation the standard is based on.
5. On the **Lines** tab, click **Add a line** and fill in:
   - **Subject** _(required)_: Select the subject.
   - **Grade** _(required)_: Select a grade the subject is applicable to.
   - **Category**: Select the curriculum category of the subject.
   - **Intracurricular Yearly Hours** _(required)_: Enter the intracurricular hours (JP)
     per year the standard prescribes.
   - **Co-Curricular Yearly Hours** _(required)_: Enter the co-curricular hours (JP) per
     year the standard prescribes.
   - **Hours Limit Type** _(required)_: Keep **Exact** or select **Maximum** or
     **Minimum**, which says how the curriculum hours are compared with these hours.
   - **Block Weekly Hours** and **Minimum Weeks**: Optionally, for a block subject.
6. Optionally, on the **Category Rules** tab, click **Add a line** for each category
   whose subjects the students choose or combine, and fill in:
   - **Grade** _(required)_: Select the grade.
   - **Category** _(required)_: Select the category.
   - **Rule Type** _(required)_: **None**, **Choice** or **Combined**.
   - **Selection Basis**: For a choice rule, who decides the choice.
   - **Min Offered**, **Min Select**, **Max Select**: For a choice rule.
   - The yearly hour ranges: For a combined rule.
   - **Counts in Total**, **Change Until Grade** and **Group Capacity**: Optionally.
7. Optionally, on the **Effective Weeks per Grade** tab, click **Add a line** for each
   grade that has other effective weeks than the header, and fill in:
   - **Grade** _(required)_: Select the grade. A grade can be listed only once.
   - **Effective Weeks** _(required)_: Enter the number of effective weeks of the grade.
   - **Intracurricular Effective Weeks**: Optionally the weeks used for the
     intracurricular weekly hours.
   - **Weekly Minutes Limit** and **Weekly Minutes Limit Type**: Optionally the weekly
     minutes a student may or must follow. Zero means no check.
8. Click **Save**.

## Post-Condition

- A new Curriculum Standard record is created and active.
- **Intracurricular Weekly Hours** and **Co-Curricular Weekly Hours** of each line are
  the yearly hours divided by the **Effective Weeks** of the grade of the line, rounded
  half-up to a whole number. A grade that is not listed on the **Effective Weeks per
  Grade** tab uses the **Effective Weeks** of the header. The intracurricular part uses
  the **Intracurricular Effective Weeks** when set, or the **Block Weekly Hours** of the
  line.
- Saving is rejected with an error when **Effective Weeks** of the header or of a grade
  is below 1, when **Weekly Minutes Limit** is negative, when a grade is listed twice on
  the **Effective Weeks per Grade** tab, when a yearly hours value is negative, when a
  grade is not applicable to its subject, or when a subject is listed twice for the same
  grade.
