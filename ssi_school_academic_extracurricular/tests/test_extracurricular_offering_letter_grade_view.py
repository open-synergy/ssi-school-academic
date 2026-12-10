# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import json

from lxml import etree
from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestExtracurricularOfferingLetterGradeView(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Check the columns of the participants tab of the offering form.

    The architecture of the form must hide the whole column, header
    included, of the grading mode that the activity does not use.
    """

    def _get_participant_modifiers(self, field_name):
        """Return the modifiers of a participants column of the form.

        P1: the returned architecture is a value of ``fields_view_get``
        that a YAML scenario cannot read (L-01).

        :param field_name: name of the field of the tree column
        :type field_name: str
        :return: modifiers decoded from the architecture
        :rtype: dict
        """
        view = self.env["school_extracurricular_offering"].fields_view_get(
            view_type="form"
        )
        arch = etree.fromstring(view["arch"])
        nodes = arch.xpath(
            "//field[@name='participant_ids']/tree/field[@name='%s']" % field_name
        )
        self.assertEqual(len(nodes), 1)
        return json.loads(nodes[0].get("modifiers"))

    def test_predicate_column_hidden_for_letter_grade(self):
        """Hide the Predicate column when the activity uses letter grades.

        P1, L-01: the modifiers come from ``fields_view_get``.
        """
        modifiers = self._get_participant_modifiers("predicate")
        self.assertEqual(
            modifiers.get("column_invisible"),
            [["parent.use_letter_grade", "=", True]],
        )

    def test_letter_grade_column_hidden_without_letter_grade(self):
        """Hide the Letter Grade column when the activity does not use it.

        P1, L-01: the modifiers come from ``fields_view_get``.
        """
        modifiers = self._get_participant_modifiers("predicate_line_id")
        self.assertEqual(
            modifiers.get("column_invisible"),
            [["parent.use_letter_grade", "=", False]],
        )
