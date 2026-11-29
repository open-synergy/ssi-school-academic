# Create Co-Curricular Dimension

> **Module:** `ssi_school_academic`\
> **Model:** `school_co_curricular_dimension`\
> **Menu:** School > Configuration > Subject & Scoring > Co-Curricular Dimensions\
> **Actor:** user in group `Co-Curricular Dimension`

## Pre-Condition

- **Access:** User is in group `Co-Curricular Dimension`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Co-Curricular Dimensions**
   menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Name** _(required)_: Enter the name of the dimension (e.g. "Creativity").
   - **Code** _(required)_: Enter a unique code identifying this dimension, or enter
     **/** if you do not need a unique identifier.
   - **Sequence**: Defaults to **10**. Enter a lower number to place the dimension
     earlier.
4. Click **Save**.

## Post-Condition

- A new Co-Curricular Dimension record is created and active.
- The eight dimensions shipped with the module (Faith and Piety, Citizenship, Critical
  Reasoning, Creativity, Collaboration, Independence, Health and Communication) already
  exist; create a record only to add another one.
- A new active dimension is listed by **Generate Lines** of the next co-curricular
  assessments.
