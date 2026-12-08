.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

====================================
School Academic - Extracurricular
====================================

Glue module between School Academic and School Extracurricular.
Compute Scores of a report card also fills the Extracurricular tab from
the extracurricular participations of the student in the academic term
of the report card. The description of each line is a sentence made
from the predicate and the name of the activity, followed by the note of
the coach when there is one. The tab is filled only while it is empty,
so computing again never duplicates a line and a line typed by hand is
kept. The line of a participation is also added to the draft report
card as soon as the coach fills in its predicate, without waiting for
Compute Scores; lines that already exist are never changed or doubled.

An extracurricular activity can also turn on **Letter Grade**. It then
takes a letter grade table (a predicate table with the usage Special) and
a list of sub-criteria, for example Speaking and Listening. The coach
gives each participant one letter grade and one grade per sub-criterion
on the participation, next to the four-level predicate, which is hidden
for such an activity. The report card line made from that participation
keeps a copy of the letter grade and of the grades of the sub-criteria,
shown as one table under the line. An activity that leaves Letter Grade
off behaves exactly as before.


Work Instruction
=================

Extracurricular
---------------

* `Edit Extracurricular <docs/school_extracurricular/02-edit.html>`_

Extracurricular Offering
------------------------

* `Assess Extracurricular Participants <docs/school_extracurricular_offering/15-assess-participants.html>`_

Report Card
---------------

* `Compute Scores of School Report Card <docs/school_report_card/03-compute-scores.html>`_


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
