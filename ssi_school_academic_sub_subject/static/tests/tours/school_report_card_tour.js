// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_academic_sub_subject.school_report_card_tour", function (
    require
) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/school_report_card/10-compute-sub-subject-scores.md
    tour.register(
        "ssi_school_academic_sub_subject_school_report_card_compute_scores",
        {
            test: true,
            url: "/web",
        },
        [
            // Flow 1 -- Open the School > Classroom > Report Cards menu.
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
                content: "Report Cards list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(School Report Cards)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only.
                },
            },
            // Flow 2 -- Open the record to compute.
            {
                content: "Open the report card",
                trigger: ".o_data_row:contains(TOUR SSA Type) .o_data_cell:first",
                extra_trigger: ".o_list_view",
            },
            // Flow 3 -- Click the Compute Scores button.
            {
                content: "Click the Compute Scores button",
                trigger: ".o_statusbar_buttons button[name='action_compute_scores']",
                extra_trigger: ".o_form_view.o_form_readonly",
            },
            // Flow 4 -- Click OK on the confirmation dialog.
            {
                content: "Confirm the dialog",
                trigger: ".modal-footer button.btn-primary",
                in_modal: true,
            },
            // Flow 5 -- Open the Subjects tab.
            {
                content: "Open the Subjects tab",
                trigger: ".o_notebook .nav-link:contains(Subjects)",
                extra_trigger: "body:not(:has(.modal))",
            },
            {
                // Post-Condition: the lines had no score before the
                // computation, so the top predicate only shows now.
                content: "The line earns the top predicate",
                trigger:
                    ".o_field_one2many[name='line_ids'] .o_data_row:contains(TOUR SSA Top)",
                run: function () {
                    // Assertion only.
                },
            },
        ]
    );
});
