# Archive Co-Curricular Dimension

> **Module:** `ssi_school_academic`\
> **Model:** `school_co_curricular_dimension`\
> **Menu:** School > Configuration > Subject & Scoring > Co-Curricular Dimensions\
> **Actor:** user in group `Co-Curricular Dimension`\
> **Active:** `true` → `false`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** The Co-Curricular Dimension is currently active.
- **Access:** User is in group `Co-Curricular Dimension`.

## Flow

1. Open the **School > Configuration > Subject & Scoring > Co-Curricular Dimensions**
   menu.
2. Select the record to archive (check the checkbox).
3. Click **Action** > **Archive**.
4. Click **OK** to confirm.

## Post-Condition

- The record is archived and no longer appears in the default list view.
- Archived Co-Curricular Dimensions cannot be selected in new records that reference a
  Co-Curricular Dimension.
- Records that already use this Co-Curricular Dimension can still be viewed.
