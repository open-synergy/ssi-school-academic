// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_academic.school_enrollment_subject_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/school_enrollment/01-fill-subject-choice.md
    tour.register(
        "ssi_school_academic_school_enrollment_fill_subject_choice",
        {test: true, url: "/web"},
        [
            tour.stepUtils.showAppsMenuItem(),
            {
                content: "Open the School app",
                trigger: '.o_app[data-menu-xmlid="ssi_school.menu_school_root"]',
            },
            {
                content: "Open the Student Activities menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school.menu_school_student_activity"]',
            },
            {
                content: "Open the Enrollments menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school.school_enrollment_menu"]',
            },
            {
                content: "Enrollments list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Enrollments)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only.
                },
            },
            {
                content: "Open the enrollment",
                trigger:
                    ".o_data_row:contains(TOUR SG Fill Student) .o_data_cell:first",
            },
            {
                content: "Click Fill Subject Choices",
                trigger:
                    ".o_statusbar_buttons button[name='action_fill_subject_choice']:enabled",
                extra_trigger: ".o_form_view",
            },
            {
                content: "Open the Subject Choices tab",
                trigger: ".o_notebook .nav-link:contains(Subject Choices)",
            },
            {
                content: "The offered subject is chosen",
                trigger:
                    ".o_field_x2many[name='subject_choice_ids'] .o_data_row:contains(TOUR SG Fill Subject)",
                run: function () {
                    // Assertion only.
                },
            },
        ]
    );
});
