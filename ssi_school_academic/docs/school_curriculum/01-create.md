# Create School Curriculum

> **Module:** `ssi_school_academic`\
> **Model:** `school_curriculum`\
> **Menu:** School > Configuration > Subject & Scoring > Curriculums\
> **Actor:** user in group `User`\
> **State:** `—` → `draft`

## Pre-Condition

- **Data:** A **School**, an **Academic Year**, a **Subject** and a **Grade** the
  subject is applicable to already exist.
- **Config:** No other curriculum that is not cancelled exists for the same School and
  Academic Year.
- **Access:** User is in group `User`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Curriculums** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Title** _(required)_: Enter the name of the curriculum.
   - **School** _(required)_: Select the school the curriculum is run in.
   - **Academic Year** _(required)_: Select the academic year of the curriculum.
   - **Effective Start** _(required)_: Enter the first date the curriculum is in force.
   - **Effective End** _(required)_: Enter the last date the curriculum is in force.
   - **Effective Weeks** _(required)_: Keep 36 or enter the number of effective weeks of
     the academic year. It applies to every grade that is not listed on the **Effective
     Weeks per Grade** tab.
   - **Curriculum Standard**: Optionally select the standard the yearly hours are
     compared with.
4. On the **Lines** tab, click **Add a line** and fill in:
   - **Subject** _(required)_: Select the subject.
   - **Grade** _(required)_: Select a grade the subject is applicable to.
   - **Category**: Select the curriculum category of the subject.
   - **Intracurricular Yearly Hours** _(required)_: Enter the intracurricular hours (JP)
     per year of one class.
   - **Co-Curricular Yearly Hours** _(required)_: Enter the co-curricular hours (JP) per
     year of one class.
   - **Total Class** _(required)_: Enter the number of classes that take the subject.
5. Optionally, on the **Effective Weeks per Grade** tab, click **Add a line** for each
   grade that has other effective weeks than the header, and fill in:
   - **Grade** _(required)_: Select the grade. A grade can be listed only once.
   - **Effective Weeks** _(required)_: Enter the number of effective weeks of the grade.
6. Click **Save**.

## Post-Condition

- A new School Curriculum record is created in **Draft** status.
- **Intracurricular Weekly Hours** and **Co-Curricular Weekly Hours** of each line are
  the yearly hours divided by the **Effective Weeks** of the grade of the line, rounded
  half-up to a whole number. A grade that is not listed on the **Effective Weeks per
  Grade** tab uses the **Effective Weeks** of the header. **Weekly Hours** is their sum,
  and **Total Time** is **Weekly Hours** times **Total Class**.
- **Minutes per Hour** of each line is copied from the grade and cannot be edited on the
  line.
- When a **Curriculum Standard** is selected, each line shows the standard yearly hours
  and a status for the intracurricular and the co-curricular hours: **Equal**,
  **Lower**, **Higher** or **Not in Standard**. The **Grade Summary** tab compares the
  totals per grade the same way. Without a standard the statuses are empty.
- The document number stays `/` until the curriculum is approved.
- Saving is rejected with an error when the school already has a curriculum that is not
  cancelled for the same academic year, when **Effective Start** is later than
  **Effective End**, when a grade is not applicable to its subject, when a subject is
  listed twice for the same grade, when **Effective Weeks** (of the header or of a
  grade) or **Total Class** is below 1, when a grade is listed twice on the **Effective
  Weeks per Grade** tab, or when a yearly hours value is negative.
