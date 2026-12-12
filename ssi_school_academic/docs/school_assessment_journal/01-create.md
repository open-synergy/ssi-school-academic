# Create School Assessment Journal

> **Module:** `ssi_school_academic`\
> **Model:** `school_assessment_journal`\
> **Menu:** School > Classroom > Assessment Journals\
> **Actor:** user in group `User`\
> **State:** `—` → `draft`

## Pre-Condition

- **Data:** An open homeroom exists, and its homeroom teacher is set.
- **Access:** User is in group `User`. A user in group `Homeroom Teacher` reaches only
  the journals of the homeroom the user leads.

## Flow

1. Open the **School > Classroom > Assessment Journals** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Homeroom** _(required)_: Select the homeroom to assess. **Academic Year**,
     **Academic Term**, **Grade**, **Grade Class** and **Homeroom Teacher** are filled
     from the homeroom.
   - **Topic** _(required)_: Type the topic of the week.
   - **Start Date** _(required)_: Select the first day of the week.
   - **End Date** _(required)_: Select the last day of the week.
4. Click **Save**.

## Post-Condition

- A new School Assessment Journal record is created in **Draft** status.
- Saving is rejected with an error when the end date is before the start date.
