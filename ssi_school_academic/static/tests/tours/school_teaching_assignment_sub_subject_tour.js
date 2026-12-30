// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_school_academic.school_teaching_assignment_sub_subject_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        // IK: docs/school_teaching_assignment/14-generate-sub-subject-score-sheets.md
        tour.register(
            "ssi_school_academic_school_teaching_assignment_generate_sub_subject_score_sheets",
            {
                test: true,
                url: "/web",
            },
            [
                // Flow 1 -- Open the Teaching Assignments menu.
                tour.stepUtils.showAppsMenuItem(),
                {
                    content: "Open the School app",
                    trigger: '.o_app[data-menu-xmlid="ssi_school.menu_school_root"]',
                },
                {
                    content: "Open the Configuration menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_school.menu_school_configuration"]',
                },
                {
                    content: "Open the Teaching Assignments menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_school_academic.school_teaching_assignment_menu"]',
                },
                {
                    content: "Teaching Assignments list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(Teaching Assignments)",
                    extra_trigger: ".o_list_view",
                    run: function () {
                        // Assertion only.
                    },
                },
                // Flow 2 -- Tick the assignments of both sub subject teachers.
                {
                    content: "Tick the first assignment",
                    trigger:
                        ".o_data_row:contains(TOUR SSG1 Teacher) .o_list_record_selector input",
                },
                {
                    content: "Tick the second assignment",
                    trigger:
                        ".o_data_row:contains(TOUR SSG2 Teacher) .o_list_record_selector input",
                },
                // Flow 3 -- Click Action and choose Generate Score Sheets.
                {
                    content: "Open the Action menu",
                    trigger: ".o_cp_action_menus button:contains(Action)",
                    run: function () {
                        this.$anchor[0].click();
                    },
                },
                {
                    content: "Click Generate Score Sheets",
                    trigger: ".o_cp_action_menus .o_menu_item a",
                    run: function () {
                        var $item = $(".o_cp_action_menus .o_menu_item a").filter(
                            function () {
                                return (
                                    $(this).text().trim() === "Generate Score Sheets"
                                );
                            }
                        );
                        $item[0].click();
                    },
                },
                {
                    content: "The Generate Score Sheets dialog is displayed",
                    trigger: ".modal-title:contains(Generate Score Sheets)",
                    in_modal: false,
                    run: function () {
                        // Assertion only.
                    },
                },
                // Flow 4 -- Click the Generate button.
                {
                    content: "Click Generate",
                    trigger: ".modal-footer button.btn-primary:contains(Generate)",
                    in_modal: true,
                },
                // Flow 5 -- Read the Result.
                {
                    content: "The Result gives two created score sheets",
                    trigger:
                        ".o_field_widget[name='result_note']:contains(Score sheets created: 2)",
                    run: function () {
                        // Assertion only.
                    },
                },
                // Flow 6 -- Click Close.
                {
                    content: "Close the dialog",
                    trigger: ".modal-footer button:contains(Close)",
                    in_modal: true,
                },
                {
                    content: "The dialog is closed",
                    trigger: ".o_list_view",
                    extra_trigger: "body:not(:has(.modal))",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        );
    }
);
