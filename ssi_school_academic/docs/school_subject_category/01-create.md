# Create Subject Category

> **Module:** `ssi_school_academic`\
> **Model:** `school_subject_category`\
> **Menu:** School > Configuration > Subject & Scoring > Subject Categories\
> **Actor:** user in group `Subject Category`

## Pre-Condition

- **Access:** User is in group `Subject Category`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Subject Categories** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Name** _(required)_: Enter the name of the category (e.g. "Local Content").
   - **Code** _(required)_: Enter a unique code identifying this category, or enter
     **/** if you do not need a unique identifier.
   - **Sequence**: Defaults to **10**. Enter a lower number to place the category
     earlier.
   - **Parent Category**: Optionally select the category this one is reported under on
     the report card.
   - **Default Rule Type** _(required)_: Keep **None** or select **Choice** or
     **Combined**; it is proposed for the category rules of curriculums.
   - **Default Selection Basis**: For **Choice**, who decides the choice.
4. Click **Save**.

## Post-Condition

- A new Subject Category record is created and active.
- The categories shipped with the module (among them General, Vocational, Mandatory,
  Arts, Local Content, Elective and Mandatory Service) already exist; create a record
  only to add another one.
- A new active category can be selected in the **Category** field of the lines of a
  curriculum and of a curriculum standard.
