# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import importlib.util
import os
from datetime import date

from odoo_yaml_test import YamlTransactionCase

from odoo.modules.module import get_module_path
from odoo.tests import tagged

MODULE = "ssi_school_academic"


@tagged("post_install", "-at_install")
class TestSchoolTeachingAssignmentMigration(YamlTransactionCase):
    """Cover the migration script of version 14.0.1.25.0.

    The script gives the teaching assignments that exist before the
    upgrade their new state: the active ones are on progress and the
    archived ones are cancelled. It is loaded from its file, which the
    YAML runner cannot do.
    """

    def setUp(self):
        """Create two teaching assignments in two terms.

        :return: None
        """
        super().setUp()
        env = self.env
        year = env["school_academic_year"].create(
            {
                "name": "SSTAM Year",
                "code": "SSTAMAY%d" % env["school_academic_year"].search_count([]),
                "date_start": date(2026, 7, 1),
                "date_end": date(2027, 6, 30),
            }
        )
        terms = env["school_academic_term"]
        for index, (start, end) in enumerate(
            (
                (date(2026, 7, 1), date(2026, 12, 31)),
                (date(2027, 1, 1), date(2027, 6, 30)),
            )
        ):
            terms |= env["school_academic_term"].create(
                {
                    "name": "SSTAM Term %d" % index,
                    "code": "SSTAMTM%d_%d"
                    % (index, env["school_academic_term"].search_count([])),
                    "date_start": start,
                    "date_end": end,
                    "year_id": year.id,
                    "state": "open",
                }
            )
        partner = env["res.partner"].create({"name": "SSTAM Home"})
        employee = env["hr.employee"].create(
            {
                "name": "SSTAM Employee",
                "company_id": env.ref("base.main_company").id,
                "address_home_id": partner.id,
            }
        )
        teacher = env["school_teacher"].create(
            {
                "name": "SSTAM Teacher",
                "code": "SSTAMTC%d" % env["school_teacher"].search_count([]),
                "employee_id": employee.id,
            }
        )
        self.active_assignment = env["school_teaching_assignment"].create(
            {"teacher_id": teacher.id, "academic_term_id": terms[0].id}
        )
        self.archived_assignment = env["school_teaching_assignment"].create(
            {"teacher_id": teacher.id, "academic_term_id": terms[1].id}
        )

    def _load_script(self):
        """Load the post-migration script of version 14.0.1.25.0.

        :return: the loaded module
        """
        path = os.path.join(
            get_module_path(MODULE),
            "migrations",
            "14.0.1.25.0",
            "post-migrate.py",
        )
        spec = importlib.util.spec_from_file_location(
            "ssi_school_academic_teaching_assignment_post_migrate", path
        )
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        return script

    def _plant_old_column(self):
        """Add the old ``active`` column and archive one assignment.

        :return: None
        """
        cr = self.env.cr
        self.env["school_teaching_assignment"].flush()
        cr.execute(
            "ALTER TABLE school_teaching_assignment "
            "ADD COLUMN IF NOT EXISTS active BOOLEAN"
        )
        cr.execute(
            "UPDATE school_teaching_assignment SET active = (id != %s) "
            "WHERE id IN %s",
            (
                self.archived_assignment.id,
                (self.active_assignment.id, self.archived_assignment.id),
            ),
        )
        self.env["school_teaching_assignment"].invalidate_cache()

    def test_old_assignments_get_their_state(self):
        """Open the active assignments and cancel the archived ones.

        Pure Python because of P10 and L-11: the script must be loaded
        from its file, which ``EVAL:`` cannot do. It runs twice to show
        that the second run changes nothing.
        """
        script = self._load_script()
        self._plant_old_column()
        sheets_before = self.env["school_score_sheet"].search_count([])
        script.migrate(self.env.cr, "14.0.1.24.1")
        self.env["school_teaching_assignment"].invalidate_cache()
        self.assertEqual(self.active_assignment.state, "open")
        self.assertEqual(self.archived_assignment.state, "cancel")
        script.migrate(self.env.cr, "14.0.1.24.1")
        self.env["school_teaching_assignment"].invalidate_cache()
        self.assertEqual(self.active_assignment.state, "open")
        self.assertEqual(self.archived_assignment.state, "cancel")
        self.assertEqual(self.env["school_score_sheet"].search_count([]), sheets_before)
