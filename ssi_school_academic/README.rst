.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

=====================
School Academic
=====================

Manages the academic master data of a school: the subjects taught, the
Subject Group each belongs to, the Grades it applies to, and the minimum
score (KKM) a student must reach on each Grade. It also manages the score
components of the report card (e.g. Daily Test 1, Assignment 1, Mid-Term
Exam), one record per slot. Report card types set how the final score is
calculated: the averaged components, the weights, the printed columns, and
the rounding threshold. Teachers record the scores of a subject on a score
sheet per grade class and academic term: the lines are generated from the open
enrollments of the class, filled in, and approved. The homeroom teacher then
makes the report card of a student for an open enrollment: one line per
subject with the final score, the minimum score and the predicate computed
from the score sheets that are done, plus the co-curricular, extracurricular,
absence and note parts written by hand, finished through approval. A report
card is printed as a PDF from one py3o template, for the Mid-Term and the Final
type.
A report card type can be set to the narrative assessment mode: it needs no
weights, and the report cards of the type hide the final score and minimum
score columns, so the report card holds predicates and descriptions only. A type
can also give a number of activity photo slots: every subject line and every
co-curricular line of its report cards then holds that many photos, each with
a caption. Both options are off by default, so existing types are unchanged.
The learning outcomes (CP) of a subject, grade and academic term, with their
learning objectives (TP), are kept as master data. Teachers choose the
objectives each daily test and assignment of a score sheet measures, and the
Learning Objective Achievement of the report card lines is filled from the
objectives of the components the student was scored for. A teacher manages
the objectives of the subject, grade and academic term of the own main
teaching lines only, and reads those, the objectives the teacher created,
and the objectives chosen on a score sheet of the teacher. The validators of
the score sheets and the Learning Objective group read every objective.
A learning objective can be grouped under a Sub-Element, the master data of one
subject and of the grades it is valid for (every grade when none is listed), and
it has Indicators (IKTP), the lines of achievement indicators that follow the
academic term of the learning outcome. A teacher manages the indicators of the
objectives of the own teaching only.
An assessment journal keeps the weekly observation notes of a homeroom: the
homeroom teacher loads the open students of the homeroom, then writes per student
and per day an anecdotal note of the type Achievement, Character or Special, with
the learning objective and indicator of an Achievement note, the achievement level
from the predicate table of the subject of the learning objective (the Grade table
when the subject has none), and photos with a caption. A line without a learning
objective has no achievement level. The journal also
holds the topic of the week and the next week plan, goes through confirm and
approval, is locked once confirmed, and is printed as the Weekly Report PDF.
A learning objective and each of its indicators can have Keywords, separated by
commas. On a line of the journal, the Objective Suggestions column lists the learning
objectives and indicators of the grade and academic term of the journal whose keywords
appear in the note, in upper or lower case, the most matching first with the matching
keywords. The suggestion never fills the learning objective or the indicator: the
teacher chooses them.
Composing the narrative of a score sheet row from the journal also fills its
Predicate: the achievement level that most learning objectives have in their latest
journal line (the indicator does not count), the lower minimum score on a tie, and
only when the level is one of the predicates of the subject. The description of a
learning objective is written in the narrative of the score sheet and of the report
card with a lower case first letter and tidy spaces, except for an acronym and the
words Tuhan and Allah. A learning objective is shown as the subject, the code and the
start of the description, and can be searched by code or by description.
A teaching assignment records, per teacher and academic term, the homerooms and
subjects the teacher teaches, as the main or as an assistant teacher, with the
weekly hours. It is a transaction document: it is made in draft, confirmed,
approved and thereby opened, and then finished or terminated, and its lines can
only be changed in draft. While it is open its lines change only through a
teaching assignment amendment, see below. When it opens, a draft score sheet is made for every
main line of a teacher who has a user, and when it is terminated the draft
score sheets of its lines are cancelled. The assignments of a term can be
copied to the next term, a new score sheet of a teacher is filled with the
teacher and the classes and subjects of the main lines, and an assistant
teacher may read, but never change, the score sheet of the homeroom and subject
assisted. A student whose enrollment opens is added to the draft score sheets of
the class and one whose enrollment is cancelled is removed from them, and a
class mutation moves the scores of the student to the score sheet of the
destination class, or is refused when the scores cannot move safely.
The access to a teaching assignment follows the workflow groups of the
document: *Viewer* reads, *User* creates, changes and confirms, and *Validator*
approves or rejects. The data ownership groups *Company*, *Company and All
Child Companies* and *All* limit the assignments a user reaches. The former
group *Teaching Assignment* is kept for compatibility only: it implies the
*User* and *All* groups, so a user who had it keeps the same access. A
teacher still reads only the own assignments.
A teaching assignment amendment changes the lines of an assignment that is open,
without a restart or a termination, so the score sheets keep their scores. Each
line of the amendment adds a line, changes the role and weekly hours of a line,
or ends a line. The amendment is confirmed and approved like any document, and
reaches done by itself once approved; only then are the lines changed. A line
that is ended stays for the record, but it is no longer counted in the weekly
hours, the uniqueness of the teacher, the choice of a score sheet line and the
copy of the assignments. It also no longer gives the access of an assistant
teacher to the score sheets, nor the access of a main teacher to the learning
objectives and their indicators. The draft and rejected score sheets of an ended line
move to the teacher of the main line that replaces it, once the assignment of
that line is open; a confirmed or done score sheet stays with the former
teacher. Changing the lines of an open assignment directly stays refused.
The co-curricular part of the report card is assessed on eight dimensions
that the module ships (Faith and Piety, Citizenship, Critical Reasoning,
Creativity, Collaboration, Independence, Health and Communication). A school
keeps the co-curricular modules of a grade, an academic term and a term type
as master data. The homeroom teacher fills one co-curricular assessment per
homeroom, term type and module: the description of each dimension and the
predicate (Very Good, Good, Fair, Poor) of every student in every dimension,
finished through approval. The assessment also lists the teachers of the project,
as facilitator or project coordinator (at most one), with the teaching hours per
week of each of them. When the scores of a report card are computed, an
empty Co-Curricular tab is filled with one sentence per assessment that is
done, for the same homeroom and the term type of the report card. A user in
the data ownership group *Homeroom Teacher* reaches only the assessments of the
homeroom led by the teacher linked to that user; the *Company* group implies
it and keeps its reach.
The same group exists for the report card: a user in the data ownership group
*Homeroom Teacher* of the report card reaches only the report cards of the
homeroom led by the teacher linked to that user, together with the workflow
group of the report card for the buttons; the *Company* group implies it and
keeps its reach. The enrollment of the homeroom is reached through the group
*Homeroom Teacher* of the enrollment, which the module ``ssi_school``
provides.
A curriculum is made for one grade. Its lines can carry an hours limit type,
block weekly hours and a minimum number of weeks, and its category rules say
whether the students take every subject of a category, choose some of them, or
share one combined allocation of hours. The subject choices of a student are
kept on the enrollment, and the students who take the same chosen subject are
taught in a subject class group, which teaching assignments and score sheets
use in place of a homeroom.

A subject can optionally be split into sub subjects, for example English
into Conversation and Grammar, taught by different teachers.

A **Sub Subject** belongs to one Subject. A curriculum line can split its
weekly lesson hours over sub subjects of its subject; the curriculum can
only be confirmed when the hours of the sub subjects add up to the weekly
hours of the line. A teaching assignment line, a teaching assignment
amendment line and the copy from the previous term carry the sub subject,
so two teachers can teach two sub subjects of one subject in one class.
Without a sub subject everything behaves as before.

Each sub subject has its own main teacher and its own score sheet. The
report card averages, per score component, the scores of all sheets of
the sub subjects, and it can only be computed once every sub subject has
a sheet for the student with all columns locked.

A line with sub subjects cannot have co-curricular hours. Block hours
and a subject chosen in groups (religion, student or individual) are
allowed.

A learning objective (TP) can be linked to a sub subject. The teacher of a
sub subject manages the objectives of that sub subject and the objectives
without one. The columns of a sub subject score sheet measure its
objectives only, the sheet needs at least one of them to be confirmed, and
its narrative is composed from the assessment journal lines of those
objectives only.

A job position holds the teaching hours per week that holding it as an
additional duty is worth, and the limit group of those hours:
*Structural* or *Other Duty*. The value is meant for duties without a
transaction of their own, such as vice principal, head of laboratory or
committee member. Zero, the default, does not reduce the mandatory teaching
hours. The limits themselves are applied by the teaching workload document
that reads these values.


Work Instruction
================

* `Create Subject <docs/school_subject/01-create.html>`_
* `Edit Subject <docs/school_subject/02-edit.html>`_
* `Archive Subject <docs/school_subject/03-archive.html>`_
* `Create Sub Subject <docs/school_sub_subject/01-create.html>`_
* `Edit Sub Subject <docs/school_sub_subject/02-edit.html>`_
* `Archive Sub Subject <docs/school_sub_subject/03-archive.html>`_
* `Set Subject Report Card Entry <docs/school_subject/04-set-direct-input.html>`_
* `Create Subject Category <docs/school_subject_category/01-create.html>`_
* `Edit Subject Category <docs/school_subject_category/02-edit.html>`_
* `Archive Subject Category <docs/school_subject_category/03-archive.html>`_
* `Create Curriculum Standard <docs/school_curriculum_standard/01-create.html>`_
* `Edit Curriculum Standard <docs/school_curriculum_standard/02-edit.html>`_
* `Archive Curriculum Standard <docs/school_curriculum_standard/03-archive.html>`_
* `Fill School Curriculum from Standard <docs/school_curriculum/15-fill-from-standard.html>`_
* `Create School Curriculum <docs/school_curriculum/01-create.html>`_
* `Edit School Curriculum <docs/school_curriculum/02-edit.html>`_
* `Fill Sub Subjects of a Curriculum Line <docs/school_curriculum/16-fill-sub-subjects.html>`_
* `Fill Subject Choices of an Enrollment <docs/school_enrollment/01-fill-subject-choice.html>`_
* `Create Subject Class Group <docs/school_study_group/01-create.html>`_
* `Start Subject Class Group <docs/school_study_group/02-open.html>`_
* `Finish Subject Class Group <docs/school_study_group/03-finish.html>`_
* `Cancel Subject Class Group <docs/school_study_group/04-cancel.html>`_
* `Form Subject Class Groups <docs/school_study_group/05-form-groups.html>`_
* `Copy Subject Class Groups From Previous Term <docs/school_study_group/06-copy-from-previous-term.html>`_
* `Add Members to Subject Class Group <docs/school_study_group/07-add-members.html>`_
* `Create Score Component <docs/school_score_component/01-create.html>`_
* `Edit Score Component <docs/school_score_component/02-edit.html>`_
* `Archive Score Component <docs/school_score_component/03-archive.html>`_
* `Create Subject Predicate Table <docs/school_score_predicate/04-create-subject-table.html>`_
* `Create Subject Outcome <docs/school_subject_outcome/01-create.html>`_
* `Edit Subject Outcome <docs/school_subject_outcome/02-edit.html>`_
* `Create Sub-Element <docs/school_subject_outcome_objective_group/01-create.html>`_
* `Edit Sub-Element <docs/school_subject_outcome_objective_group/02-edit.html>`_
* `Create Learning Objective <docs/school_subject_outcome_objective/01-create.html>`_
* `Edit Learning Objective <docs/school_subject_outcome_objective/02-edit.html>`_
* `Delete Learning Objective <docs/school_subject_outcome_objective/03-delete.html>`_
* `Create Learning Objective of a Sub Subject <docs/school_subject_outcome_objective/04-create-sub-subject-objective.html>`_
* `Create Teaching Assignment <docs/school_teaching_assignment/01-create.html>`_
* `Edit Teaching Assignment <docs/school_teaching_assignment/02-edit.html>`_
* `Generate Score Sheets from Teaching Assignment <docs/school_teaching_assignment/03-generate-score-sheets.html>`_
* `Copy Teaching Assignments from the Previous Term <docs/school_teaching_assignment/04-copy-from-previous-term.html>`_
* `Delete Teaching Assignment <docs/school_teaching_assignment/05-delete.html>`_
* `Confirm Teaching Assignment <docs/school_teaching_assignment/06-confirm.html>`_
* `Approve Teaching Assignment <docs/school_teaching_assignment/07-approve.html>`_
* `Reject Teaching Assignment <docs/school_teaching_assignment/08-reject.html>`_
* `Finish Teaching Assignment <docs/school_teaching_assignment/09-finish.html>`_
* `Terminate Teaching Assignment <docs/school_teaching_assignment/10-terminate.html>`_
* `Cancel Teaching Assignment <docs/school_teaching_assignment/11-cancel.html>`_
* `Restart Teaching Assignment <docs/school_teaching_assignment/12-restart.html>`_
* `Restart Approval of Teaching Assignment <docs/school_teaching_assignment/13-restart-approval.html>`_
* `Generate Score Sheets of Sub Subject Teachers <docs/school_teaching_assignment/14-generate-sub-subject-score-sheets.html>`_
* `Create Teaching Assignment Amendment <docs/school_teaching_assignment_amendment/01-create.html>`_
* `Edit Teaching Assignment Amendment <docs/school_teaching_assignment_amendment/02-edit.html>`_
* `Delete Teaching Assignment Amendment <docs/school_teaching_assignment_amendment/03-delete.html>`_
* `Confirm Teaching Assignment Amendment <docs/school_teaching_assignment_amendment/04-confirm.html>`_
* `Approve Teaching Assignment Amendment <docs/school_teaching_assignment_amendment/05-approve.html>`_
* `Reject Teaching Assignment Amendment <docs/school_teaching_assignment_amendment/06-reject.html>`_
* `Cancel Teaching Assignment Amendment <docs/school_teaching_assignment_amendment/10-cancel.html>`_
* `Restart Teaching Assignment Amendment <docs/school_teaching_assignment_amendment/12-restart.html>`_
* `Reset Number of Teaching Assignment Amendment <docs/school_teaching_assignment_amendment/13-reset-number.html>`_
* `Restart Approval of Teaching Assignment Amendment <docs/school_teaching_assignment_amendment/14-restart-approval.html>`_
* `Reload Template Policy of Teaching Assignment Amendment <docs/school_teaching_assignment_amendment/15-reload-template-policy.html>`_
* `Create Report Card Main Subject <docs/school_report_card_main_subject/01-create.html>`_
* `Edit Report Card Main Subject <docs/school_report_card_main_subject/02-edit.html>`_
* `Archive Report Card Main Subject <docs/school_report_card_main_subject/03-archive.html>`_
* `Create Report Card Type <docs/school_report_card_type/01-create.html>`_
* `Edit Report Card Type <docs/school_report_card_type/02-edit.html>`_
* `Archive Report Card Type <docs/school_report_card_type/03-archive.html>`_
* `Create Narrative Report Card Type <docs/school_report_card_type/04-create-narrative.html>`_
* `Create School Score Sheet <docs/school_score_sheet/01-create.html>`_
* `Generate Lines of School Score Sheet <docs/school_score_sheet/02-generate-lines.html>`_
* `Confirm School Score Sheet <docs/school_score_sheet/03-confirm.html>`_
* `Approve School Score Sheet <docs/school_score_sheet/04-approve.html>`_
* `Reject School Score Sheet <docs/school_score_sheet/05-reject.html>`_
* `Cancel School Score Sheet <docs/school_score_sheet/06-cancel.html>`_
* `Restart School Score Sheet Approval Process <docs/school_score_sheet/07-restart-approval.html>`_
* `Enter Scores of School Score Sheet <docs/school_score_sheet/08-enter-scores.html>`_
* `Choose Learning Objectives of School Score Sheet <docs/school_score_sheet/09-choose-objectives.html>`_
* `Lock Column of School Score Sheet <docs/school_score_sheet/10-lock-column.html>`_
* `Unlock Column of School Score Sheet <docs/school_score_sheet/11-unlock-column.html>`_
* `Enter Direct Input of School Score Sheet <docs/school_score_sheet/12-enter-direct-input.html>`_
* `Fill Activity Photos of School Score Sheet <docs/school_score_sheet/13-fill-activity-photos.html>`_
* `Fill from Assessment Journal of School Score Sheet <docs/school_score_sheet/14-fill-from-assessment-journal.html>`_
* `Choose Journal Photo of School Score Sheet <docs/school_score_sheet/15-choose-journal-photo.html>`_
* `Compose Student Narrative of School Score Sheet <docs/school_score_sheet/16-compose-student-narrative.html>`_
* `Create School Report Card <docs/school_report_card/01-create.html>`_
* `Generate Lines of School Report Card <docs/school_report_card/02-generate-lines.html>`_
* `Compute Scores of School Report Card <docs/school_report_card/03-compute-scores.html>`_
* `Confirm School Report Card <docs/school_report_card/04-confirm.html>`_
* `Approve School Report Card <docs/school_report_card/05-approve.html>`_
* `Reject School Report Card <docs/school_report_card/06-reject.html>`_
* `Cancel School Report Card <docs/school_report_card/07-cancel.html>`_
* `Print School Report Card <docs/school_report_card/08-print.html>`_
* `Refill Learning Objective of School Report Card <docs/school_report_card/09-refill-learning-objective.html>`_
* `Compute Scores of a Subject with Sub Subjects <docs/school_report_card/10-compute-sub-subject-scores.html>`_
* `Create Co-Curricular Dimension <docs/school_co_curricular_dimension/01-create.html>`_
* `Edit Co-Curricular Dimension <docs/school_co_curricular_dimension/02-edit.html>`_
* `Archive Co-Curricular Dimension <docs/school_co_curricular_dimension/03-archive.html>`_
* `Create Co-Curricular <docs/school_co_curricular/01-create.html>`_
* `Edit Co-Curricular <docs/school_co_curricular/02-edit.html>`_
* `Archive Co-Curricular <docs/school_co_curricular/03-archive.html>`_
* `Set Predicate Table of Co-Curricular <docs/school_co_curricular/04-set-predicate-table.html>`_
* `Create School Co-Curricular Assessment <docs/school_co_curricular_assessment/01-create.html>`_
* `Generate Lines of School Co-Curricular Assessment <docs/school_co_curricular_assessment/02-generate-lines.html>`_
* `Confirm School Co-Curricular Assessment <docs/school_co_curricular_assessment/03-confirm.html>`_
* `Approve School Co-Curricular Assessment <docs/school_co_curricular_assessment/04-approve.html>`_
* `Reject School Co-Curricular Assessment <docs/school_co_curricular_assessment/05-reject.html>`_
* `Cancel School Co-Curricular Assessment <docs/school_co_curricular_assessment/06-cancel.html>`_
* `Enter Predicates of School Co-Curricular Assessment <docs/school_co_curricular_assessment/07-enter-predicates.html>`_
* `Enter Table Predicates of School Co-Curricular Assessment <docs/school_co_curricular_assessment/08-enter-table-predicates.html>`_
* `Fill Activity Photos of School Co-Curricular Assessment <docs/school_co_curricular_assessment/09-fill-activity-photos.html>`_
* `Assign Teachers of School Co-Curricular Assessment <docs/school_co_curricular_assessment/10-assign-teachers.html>`_
* `Create School Assessment Journal <docs/school_assessment_journal/01-create.html>`_
* `Load Homeroom Students into School Assessment Journal <docs/school_assessment_journal/02-load-homeroom-students.html>`_
* `Confirm School Assessment Journal <docs/school_assessment_journal/03-confirm.html>`_
* `Approve School Assessment Journal <docs/school_assessment_journal/04-approve.html>`_
* `Reject School Assessment Journal <docs/school_assessment_journal/05-reject.html>`_
* `Cancel School Assessment Journal <docs/school_assessment_journal/06-cancel.html>`_
* `Restart School Assessment Journal <docs/school_assessment_journal/07-restart.html>`_
* `Print Weekly Report of School Assessment Journal <docs/school_assessment_journal/08-print-weekly-report.html>`_
* `Use Objective Suggestions of School Assessment Journal <docs/school_assessment_journal/09-use-objective-suggestions.html>`_


Installation
============

To install this module, you need to:

1.  Clone the branch 14.0 of the repository https://github.com/open-synergy/ssi-school-academic
2.  Add the path to this repository in your configuration (addons-path)
3.  Update the module list (Must be on developer mode)
4.  Go to menu *Apps -> Apps -> Main Apps*
5.  Search For *School Academic*
6.  Install the module


Usage
=====

* A **Score Predicate** table has a **Usage**. **Grade** tables are matched to the
  grade of a report card, one active table per grade. A **Special** table needs no
  grade and is only used by the subjects that select it in the **Predicate Table**
  field of their **Report Card** tab.
* Tick **Direct Input** on a **Subject** when its predicate and description are
  entered by the subject teacher directly on the **Students** tab of the score sheet,
  without score lines. The **Generate Score Sheets** wizard still makes the sheet of such
  a subject, and **Compute Scores** copies the predicate and the description to the report
  card line. The **Description Templates** of the subject propose the description of each
  predicate; write ``{nickname}`` where the nickname of the student must appear (the name
  is used when the student has no nickname).
* Every score sheet has a **Students** tab with one row per open enrollment, made when the
  lines are generated. The activity photos of a student are added on that row, up to the
  highest **Activity Photo Slots** of the report card types of the grade. **Compute
  Scores** copies the photos to the line of the subject on the report card.
* On a draft score sheet of a **Direct Input** subject, the **Compose Narrative from Journal**
  button on a row of the **Students** tab fills the **Description** of that student from
  the achievement lines of the assessment journal of the same subject and academic term,
  and **Fill from Assessment Journal** in the header does it for every row. The objectives
  are grouped by achievement level and the student is named by the nickname; the text can
  still be edited. In the same row, **Journal Photos** picks photos of the journal lines of
  that student without uploading them again; they count in the **Activity Photo Slots** and
  are copied to the report card with the uploaded ones.
* Every co-curricular assessment has an **Activity Photos** tab with one row per open
  enrollment, made when the lines are generated. The person in charge adds the activity
  photos of a student on that row while the assessment is draft, up to the highest
  **Activity Photo Slots** of the report card types of the term type and the grade. When
  the line of the assessment is made on the report card of the student, the photos are
  copied to it; the photos of a co-curricular line cannot be changed on the report card.
* The **Teachers** tab of a co-curricular assessment lists the facilitators and the
  project coordinator with their weekly hours. It can only be changed while the
  assessment is draft.
* The **Subject Teacher** group no longer opens a report card entry list: the teacher
  enters a direct input subject on the score sheet, and nobody can change a direct input
  line of the report card by hand.
* The **Learning Objective Achievement** of a report card line is filled when the
  lines are generated and when the scores are computed, but only when it is empty.
  The text stays editable. The **Refill Learning Objective** button overwrites it.
  Mid-term and final exams are not linked to learning objectives.
* A **Sub-Element** is chosen on a learning objective, in its form or in the row of the
  **Learning Objectives** tab of a learning outcome. Only the sub-elements of the subject
  of the outcome, valid for its grade, are offered, and a sub-element of another subject or
  grade is refused on save. The **Indicators** tab of a learning objective holds its
  indicators, and they are deleted with the objective.
* In the **Scores** tab of a score sheet, a **Score** cell that was never filled shows
  empty. Type ``0`` to enter a zero score: it counts in the average and the final score.
  Empty the cell to take the score back: an empty cell does not count.
* The print of a Mid-Term report card shows the score component columns you set in
  the **Display** tab of the Report Card Type, under **Printed Columns**. Each line is
  one column with a **Component**, an optional **Print Title** and a **Sequence** that
  gives its position. An empty **Print Title** prints the name of the component. A type
  has zero to four columns and the table has exactly those columns plus the final
  score, without empty columns. A component can be printed once per type. The final
  score is not changed: components that are not printed still count in it.
* Check **Auto-Create on Enrollment Open** on a **Report Card Type** to get a draft
  report card of that type for every enrollment that has a homeroom and matches the
  type's **Applicable Schools** and **Applicable Grades** (empty means all schools or
  all grades) as soon as the enrollment is opened, whether through its approval, the start button or the open of
  several enrollments at once. The report card has one line per subject of the grade
  and no score; the scores stay empty until you click **Compute Scores**. An enrollment
  without a homeroom gets none, and a type that already has a live report card for the
  enrollment does not get a second one. When the enrollment is cancelled, its draft
  report cards are cancelled too; a confirmed or done report card is left as it is.
* An **Assessment Journal** belongs to one homeroom and one week. **Load Homeroom
  Students** adds a line for every open student of the homeroom that has none yet and
  keeps the lines already written, so it can be clicked again. A line of the
  **Achievement** note type needs a **Learning Objective** before the journal is
  confirmed; **Character** and **Special** lines need none. The journal and its lines
  can only be changed in draft. A homeroom teacher reads and writes only the journals
  of the homeroom the teacher leads; the **Assessment Journal Coordinator** group reads
  and writes the journals of the company, and a **User** without data ownership sees
  none. **Weekly Report** is printed from the **Print** menu of the journal. The
  **Anecdotal Note** is the first column after the student on a journal line. When
  **KPIL-Style Assessment** is enabled on the school, the **Achievement Level** is
  hidden from the journal lines, and the **Weekly Report** only holds the header, the
  **Next Week Plan & Follow-up** and, per student, the dated anecdotal notes.
* The **Assessment Trend Thresholds** tab of a school holds, per trend (**Emerging**,
  **Developing**, **Consistent**), the minimum number of times a learning objective or
  indicator must appear in the assessment journal. A new school starts with 1, 2 and 4.
  With **KPIL-Style Assessment** enabled, **Fill from Assessment Journal** writes one
  paragraph per learning outcome with these labels, also from journal lines without an
  achievement level, and leaves the **Predicate** as it is.
* When a **Co-Curricular Assessment** becomes done, every draft report card of the same
  homeroom and term type gets one line for it in the **Co-Curricular** tab, without
  **Compute Scores**, and the line without an assessment (**-**) is removed. A line
  that is already there, typed by hand or written for this assessment, is kept and not
  doubled. **Compute Scores** still fills only an empty tab, so an assessment that was
  done before the report card was made, in a tab that already has a line, is not added
  by it: empty the tab and compute again.
* The **Phase** of the grade is filled on the grade form and printed in the page
  header of the report card.
* The **Main Subjects** menu lists the subjects that break a tie in the rank of the
  students, per **Grade** and optionally per **Expertise Program**. A record with an
  empty program is the fallback of the grade. Only one active record is allowed for
  the same grade and program.
* The **Report Card Ledger** menu (Classroom) opens a wizard where you pick a
  **Grade Class**, an **Academic Term** and a **Report Card Type**. **Show** displays the
  ledger of the class on screen and **Print** prints it as a PDF file. A row is listed
  for every enrollment of the class and term that is on progress or done, and only the
  report cards that are done give a score. A student without a done report card is
  listed with dashes and without a rank, below the other students. The rank follows the
  total; a tie is broken by the main subjects of the class and then by all the subjects.
  A score below the minimum score (KKM) of its subject is shown on a red background.
* The **Scores** tab of a co-curricular assessment is a matrix: one row per student,
  labelled with the student code, a dash and the student name, and one column per
  dimension. Choose the **Predicate** in each cell while the assessment is draft; the
  cells are locked in any other status. A cell exists only where a score line exists,
  so use **Generate Lines** to create the full set of lines first. The matrix never
  adds or removes a line.
* A **Co-Curricular** module can select a **Predicate Table** (usage **Special**), for
  example one with the three predicates BSB, BSH and MB. The assessments of the module
  then show a **Scores** tab where each cell is chosen from the lines of that table, and
  the co-curricular sentence of the report card is built from the description of the
  chosen lines, the highest minimum score first, with the lines that need improvement
  in one last clause. Without a table the four default predicates and their sentence
  are unchanged. The table cannot be replaced once a score of the module holds a line
  of the old table.
* To show the Print wizard of the SSI document form, configure the
  **Print Document Type** in the user interface; it is not part of this module.
* A **Curriculum** keeps one **Effective Weeks** value in its header (36 by default).
  A grade that runs another number of weeks, for example 24 for the final grade, is
  listed on the **Effective Weeks per Grade** tab with its own weeks; a grade that is
  not listed there uses the header value. Each line holds the **Intracurricular Yearly Hours** and the
  **Co-Curricular Yearly Hours** (JP per year), a **Category** chosen from
  the **Subject Categories** and the **Minutes per Hour**. The weekly hours of each part are the yearly hours divided
  by the effective weeks of its grade, rounded half-up to a whole number (2.5 becomes 3), and the
  **Weekly Hours** of the line is the sum of the two rounded parts. The **Minutes per
  Hour** is copied from the **Minutes per Hour** of the grade when the grade is chosen
  on the line; it is read-only on the line, and a later change of the
  grade does not touch lines that already exist.
* A curriculum has one **Grade**. A school has one curriculum per academic year and
  grade that is not cancelled. The upgrade to 14.0.1.46.0 splits a draft curriculum
  with several grades into one curriculum per grade; curriculums that left draft keep
  their lines and have no grade.
* The **Category Rules** tab of a curriculum or a standard sets, per grade and category,
  a **Choice** rule (religion, student, school or individual basis, with offered and
  selected counts and group capacity) or a **Combined** rule (a range of yearly hours for
  the whole category), and whether the hours count in the grade total.
* **Fill Subject Choices** on an enrollment fills the choices of the rules that have
  none; the choices are checked when the enrollment opens. The report card lists only
  the subjects the student chose, grouped by the report category.
* A **Subject Class Group** (menu **Subject Class Groups**) gathers the students who take
  one chosen subject. **Form Subject Class Groups** makes draft groups from the choices,
  **Copy Subject Class Groups** takes the groups of an earlier term, and **Add Members**
  puts students in a group. Teaching assignment lines and score sheets refer to either a
  **Class Group** or a **Subject Class Group**.
* A **Subject Category** (menu **Subject Categories** under Configuration, Subject &
  Scoring) is master data kept by the school: a code, a name, a sequence, and it can be
  archived. The module ships five categories (Mandatory, Arts, Local Content, Elective
  and Mandatory Service) and further ones such as General and Vocational. A category can
  have a **Parent Category** and a default rule type. The category is global and does not belong to an operating
  unit. The lines of a curriculum and of a curriculum standard choose it; **Fill from
  Standard** copies it from the standard line.
* A **Curriculum Standard** (menu **Curriculum Standards** under Configuration) is master
  data that lists, per subject and grade, the **Intracurricular Yearly Hours** and the
  **Co-Curricular Yearly Hours** a regulation prescribes, with its own **Effective
  Weeks** and **Regulation** reference. Like a curriculum, it can list other effective
  weeks for single grades on the **Effective Weeks per Grade** tab. A standard can span
  several education levels.
  When a new regulation applies, create a new standard and archive the old one.
* A draft **Curriculum** can refer to one **Curriculum Standard**; it is optional. The
  **Fill from Standard** button adds one line for each subject and grade of the standard
  that the curriculum does not list yet, and one effective weeks row for each grade of
  the standard that the curriculum does not list yet. Lines and rows that exist are not
  changed, running it again adds nothing, and the **Effective Weeks** of the curriculum
  header is not copied.
* Each curriculum line shows the yearly hours of the standard and a status for the
  intracurricular and the co-curricular hours separately: **Equal**, **Within Limit**,
  **Lower**,
  **Higher**, or **Not in Standard** when the standard has no line for the subject and
  grade. The **Grade Summary** tab compares the total yearly hours per grade the same
  way. The statuses always follow the current content of the standard; they are empty
  when the curriculum has no standard.
* A record without a name of its own, such as a curriculum line or a report card
  line, is shown in a selection field by the texts of its parts (for example
  ``<subject> - <grade>``) and can be searched by any of them.
* A **Special** predicate table cannot be archived while an active **Subject** or
  co-curricular module uses it; remove the table from them first. A **Grade** table
  can still be archived.
* Changing the subject, grade or academic term of a learning outcome, or moving a
  learning objective to another outcome, checks the objectives again: the change is
  refused when a **Sub-Element** or a score sheet column no longer fits.
* A learning objective chosen on a score sheet column cannot be deleted, neither on
  its own nor with its learning outcome; remove it from the columns first.
* A **Report Card Type** can select a **Print Action**, a report action of the report
  card. The **Print Report Card** button of a report card prints with that action, or
  with the standard report card when the type has none.
* Restarting a rejected or cancelled curriculum that has no grade takes the grade
  from its lines and effective weeks; each other grade becomes its own draft
  curriculum. A curriculum without grade and without lines cannot be restarted.

Known issues / Roadmap
======================

* In the **Scores** matrix of a co-curricular assessment, two students with the same
  name who both still have the code ``/`` are shown in one row, because the row is
  identified by its label.
* A dimension added by hand in the **Dimensions** tab gets its column in the **Scores**
  matrix only after **Generate Lines** is run again.
* The **Category** of the existing curriculum lines is emptied by the upgrade, because
  the old values (General, Vocational) are not curriculum categories. Fill it again.
* The upgrade to 14.0.1.34.0 turns the old fixed **Category** of the curriculum lines
  and of the curriculum standard lines into the matching **Subject Category** record;
  an empty category stays empty and a value that matches none of the five records is
  left empty. The old ``category`` column is kept in the database as a legacy column.

Bug Tracker
===========

Bugs are tracked on `GitHub Issues
<https://github.com/open-synergy/ssi-school-academic/issues>`_. In case of trouble, please
check there if your issue has already been reported. If you spotted it first,
help us smash it by providing detailed and welcomed feedback.


Credits
=======

Contributors
------------

* Andhitia Rama <andhitia.r@gmail.com>

Maintainer
----------

.. image:: https://simetri-sinergi.id/logo.png
   :alt: PT. Simetri Sinergi Indonesia
   :target: https://simetri-sinergi.id

This module is maintained by the PT. Simetri Sinergi Indonesia.
