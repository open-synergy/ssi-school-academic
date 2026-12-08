/* Copyright 2026 OpenSynergy Indonesia
 * Copyright 2026 PT. Simetri Sinergi Indonesia
 * License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl). */
odoo.define("ssi_school_academic_extracurricular.school_report_card_tour", function (
    require
) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/school_report_card/03-compute-scores.md
    // (E2a delta - Additional Post-Condition)
    tour.register(
        "ssi_school_academic_extracurricular_school_report_card_compute_scores",
        {
            test: true,
            url: "/web",
        },
        [
            // Base Flow 1 - Open the School > Classroom > Report Cards
            // menu.
            tour.stepUtils.showAppsMenuItem(),
            {
                content: "Open the School app",
                trigger: '.o_app[data-menu-xmlid="ssi_school.menu_school_root"]',
            },
            {
                content: "Open the Classroom menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school.menu_school_classroom"]',
            },
            {
                content: "Open the Report Cards menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school_academic.school_report_card_menu"]',
            },
            {
                // Gate on the TARGET action title, not on any list view.
                content: "School Report Cards list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(School Report Cards)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },

            // Base Flow 2 - Open the record to compute.
            {
                content: "Open the record",
                trigger: ".o_data_row:contains(TOUR ACE Type) .o_data_cell:first",
            },
            {
                content: "Form is open",
                trigger: ".o_form_view",
                extra_trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },

            // Base Flow 3 - Click the Compute Scores button.
            {
                content: "Click the Compute Scores button",
                trigger: ".o_statusbar_buttons button[name='action_compute_scores']",
                extra_trigger: ".o_form_view",
            },

            // Base Flow 4 - Click OK on the confirmation dialog.
            {
                content: "Confirm the dialog",
                trigger: ".modal-footer button.btn-primary",
                in_modal: true,
            },

            // Delta Post-Condition - the Extracurricular tab is filled.
            {
                content: "Open the Extracurricular tab",
                trigger: ".o_notebook .nav-link:contains(Extracurricular)",
                extra_trigger: "body:not(:has(.modal))",
            },
            {
                content: "The line shows the sentence and the coach note",
                trigger:
                    ".o_field_one2many[name='extracurricular_ids'] .o_data_row:contains(Very good in joining the TOUR ACE Club activity. Keen)",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
            {
                // The Letter Grade column shows the letter grade of the
                // participation next to the sentence made from its
                // description.
                content: "The letter graded line shows the Letter Grade",
                trigger:
                    ".o_field_one2many[name='extracurricular_ids'] .o_data_row:contains(Excellent in joining the TOUR ACE Speaking activity):contains(TOUR ACE Alpha)",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
        ]
    );
});
