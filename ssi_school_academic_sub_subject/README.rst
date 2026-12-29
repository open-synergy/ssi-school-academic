.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

===============================
School Academic - Sub Subject
===============================

Optional split of a subject into sub subjects, for example English into
Conversation and Grammar, taught by different teachers.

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


Work Instruction
================

Sub Subject
-----------

* `Create Sub Subject <docs/school_sub_subject/01-create.html>`_
* `Edit Sub Subject <docs/school_sub_subject/02-edit.html>`_
* `Archive Sub Subject <docs/school_sub_subject/03-archive.html>`_

Curriculum
----------

* `Fill Sub Subjects of a Curriculum Line <docs/school_curriculum/16-fill-sub-subjects.html>`_

Learning Objective
------------------

* `Create Learning Objective of a Sub Subject <docs/school_subject_outcome_objective/04-create-sub-subject-objective.html>`_

Teaching Assignment
-------------------

* `Generate Score Sheets of Sub Subject Teachers <docs/school_teaching_assignment/14-generate-sub-subject-score-sheets.html>`_

Report Card
-----------

* `Compute Scores of a Subject with Sub Subjects <docs/school_report_card/10-compute-sub-subject-scores.html>`_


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
