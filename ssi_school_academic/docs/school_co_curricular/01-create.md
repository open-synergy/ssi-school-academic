# Create Co-Curricular

> **Module:** `ssi_school_academic`\
> **Model:** `school_co_curricular`\
> **Menu:** School > Configuration > Subject & Scoring > Co-Curriculars\
> **Actor:** user in group `Co-Curricular`

## Pre-Condition

- **Data:** The Grade and the Academic Term already exist.
- **Access:** User is in group `Co-Curricular`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Co-Curriculars** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Name** _(required)_: Enter the title of the module (e.g. "Local Culture
     Project").
   - **Code** _(required)_: Enter a unique code identifying this module, or enter **/**
     if you do not need a unique identifier.
   - **Theme** _(required)_: Enter the theme the module belongs to (e.g. "Local
     Wisdom").
   - **Grade** _(required)_: Select the grade the module is made for.
   - **Academic Term** _(required)_: Select the academic term the module is run in.
   - **Term Type** _(required)_: Select **Mid-Term** or **Final**.
4. Click **Save**.

## Post-Condition

- A new Co-Curricular record is created and active.
- The module can be selected in a co-curricular assessment of a homeroom of the same
  grade, academic term and term type.
- The theme and the title are printed in the **Theme** column of the Co-Curricular tab
  of the report card as _theme: title_.
