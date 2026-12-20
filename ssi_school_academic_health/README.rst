.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

=========================
School Academic - Health
=========================

Glue module between School Academic and School Health Examination.
A Report Card Type gains the option **Show Health Data**, off by
default. For a type that ticks it, Compute Scores of a report card fills
the **Health** tab from the latest done health examination of the
student in the academic term of the report card: one line per scored
aspect, with the chosen value of a choice aspect or the number and the
unit of a numeric aspect such as the weight, the height and the head
circumference, and the **Health Note** from the note of the examination.
The tab is filled only while it is empty, so computing again never
duplicates a line and a line or a note edited by hand is kept.

The option applies to every school level, and a type that leaves it off
behaves exactly as before. The health section follows the access to the
report card, so a homeroom teacher who is not in a health group still
reads the section of the own report cards, while the health examination
itself stays limited to the health groups.


Work Instruction
=================

Report Card
---------------

* `Compute Scores of School Report Card <docs/school_report_card/03-compute-scores.html>`_

Report Card Type
-----------------

* `Edit Report Card Type <docs/school_report_card_type/02-edit.html>`_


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
