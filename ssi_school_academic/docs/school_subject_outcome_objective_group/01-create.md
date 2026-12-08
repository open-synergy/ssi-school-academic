# Create Sub-Element

> **Module:** `ssi_school_academic`\
> **Model:** `school_subject_outcome_objective_group`\
> **Menu:** School > Configuration > Subject & Scoring > Sub-Elements\
> **Actor:** user in group `Sub-Element`

## Pre-Condition

- **Data:** The **Subject** the sub-element is for already exists. The **Grades** it is
  valid for, if any, already exist.
- **Access:** User is in group `Sub-Element`. Other internal users only read the
  sub-elements.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Sub-Elements** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the fields:
   - **Name** _(required)_: Enter the name of the sub-element.
   - **Code** _(required)_: Enter a unique code identifying this record, or enter **/**
     if you do not need a unique identifier.
   - **Subject** _(required)_: Select the subject the sub-element belongs to.
   - **Grades**: Select the grades the sub-element is valid for. Leave it empty to make
     the sub-element valid for every grade of the subject.
4. Click **Save**.

## Post-Condition

- A new Sub-Element record is created and active.
- The sub-element can be chosen on a learning objective (TP) of the same subject, and of
  one of its grades when grades are listed. A learning objective with a sub-element of
  another subject, or of grades that do not include its grade, is refused on save.
