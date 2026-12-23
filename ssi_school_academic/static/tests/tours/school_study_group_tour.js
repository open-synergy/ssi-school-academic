// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_academic.school_study_group_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // Flow 1 of every school_study_group work instruction: open the
    // School > Configuration menu and the menu of the action.
    // "Subject & Scoring" is a level-3 grouping menuitem without action=,
    // so 14.0 renders it as a header without data-menu-xmlid.
    function openConfigurationMenu(xmlid) {
        return [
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
                content: "Open the menu",
                trigger: '.o_menu_sections [data-menu-xmlid="' + xmlid + '"]',
            },
        ];
    }

    function openGroupList() {
        return openConfigurationMenu(
            "ssi_school_academic.school_study_group_menu"
        ).concat([
            {
                content: "Subject Class Groups list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Subject Class Groups)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only.
                },
            },
        ]);
    }

    function openGroup(label) {
        return openGroupList().concat([
            {
                content: "Open the group",
                trigger:
                    ".o_data_row:contains(TOUR SG " +
                    label +
                    " Subject) .o_data_cell:first",
                extra_trigger: ".o_list_view",
            },
            {
                content: "Form is open",
                trigger: ".o_form_view",
                run: function () {
                    // Assertion only.
                },
            },
        ]);
    }

    function pickMany2one(field, text) {
        return [
            {
                content: "Fill in " + field,
                trigger: ".o_field_many2one[name='" + field + "'] input",
                run: "text " + text,
            },
            {
                content: "Pick " + field + " from the dropdown",
                trigger:
                    ".ui-autocomplete:visible .ui-menu-item a:contains(" + text + ")",
                in_modal: false,
            },
        ];
    }

    function statusIs(state) {
        return {
            content: "Status is " + state,
            trigger:
                ".o_statusbar_status .o_arrow_button[data-value='" +
                state +
                "'].btn-primary",
            extra_trigger: "body:not(:has(.modal))",
            run: function () {
                // Assertion only.
            },
        };
    }

    function clickWorkflowButton(name, state) {
        return [
            {
                content: "Click the " + name + " button",
                trigger: ".o_statusbar_buttons button[name='" + name + "']:enabled",
                extra_trigger: ".o_form_view",
            },
            {
                content: "Confirm the dialog",
                trigger: ".modal-footer button.btn-primary",
                in_modal: true,
            },
            statusIs(state),
        ];
    }

    function resultIsShown() {
        return {
            content: "The result is shown",
            trigger: ".o_field_widget[name='result_note']:contains(Groups)",
            run: function () {
                // Assertion only.
            },
        };
    }

    // IK: docs/school_study_group/01-create.md
    tour.register(
        "ssi_school_academic_school_study_group_create",
        {test: true, url: "/web"},
        [].concat(
            openGroupList(),
            [
                {
                    content: "Click Create",
                    trigger: ".o_list_button_add",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open in edit mode",
                    trigger: ".o_form_view.o_form_editable",
                    run: function () {
                        // Assertion only.
                    },
                },
            ],
            pickMany2one("school_id", "TOUR SG Create School"),
            pickMany2one("academic_term_id", "TOUR SG Create Term"),
            pickMany2one("grade_id", "TOUR SG Create Grade"),
            pickMany2one("subject_id", "TOUR SG Create Subject"),
            [
                {
                    content: "Save",
                    trigger: ".o_form_button_save",
                },
                statusIs("draft"),
            ]
        )
    );

    // IK: docs/school_study_group/02-open.md
    tour.register(
        "ssi_school_academic_school_study_group_open",
        {test: true, url: "/web"},
        [].concat(openGroup("Open"), clickWorkflowButton("action_open", "open"))
    );

    // IK: docs/school_study_group/03-finish.md
    tour.register(
        "ssi_school_academic_school_study_group_finish",
        {test: true, url: "/web"},
        [].concat(openGroup("Finish"), clickWorkflowButton("action_done", "done"))
    );

    // IK: docs/school_study_group/04-cancel.md
    tour.register(
        "ssi_school_academic_school_study_group_cancel",
        {test: true, url: "/web"},
        [].concat(openGroup("Cancel"), [
            {
                content: "Click the Cancel button",
                trigger: ".o_statusbar_buttons button:enabled:contains('Cancel')",
                extra_trigger: ".o_form_view",
            },
            {
                content: "Select the Cancel Reason",
                trigger:
                    ".o_field_widget[name='cancel_reason_id'] .o_radio_item:contains(TOUR SG Cancel Reason) input",
                in_modal: true,
            },
            {
                content: "Confirm the wizard",
                trigger: ".modal-footer button[name='action_confirm']",
            },
            {
                content: "Confirm the dialog",
                trigger: ".modal-footer button.btn-primary",
                in_modal: true,
            },
            statusIs("cancel"),
        ])
    );

    // IK: docs/school_study_group/05-form-groups.md
    tour.register(
        "ssi_school_academic_school_study_group_form_groups",
        {test: true, url: "/web"},
        [].concat(
            openConfigurationMenu("ssi_school_academic.form_study_group_menu"),
            pickMany2one("school_id", "TOUR SG Form School"),
            pickMany2one("academic_term_id", "TOUR SG Form Term"),
            pickMany2one("grade_id", "TOUR SG Form Grade"),
            [
                {
                    content: "Click Form Groups",
                    trigger: ".modal-footer button[name='action_form']",
                },
                resultIsShown(),
            ]
        )
    );

    // IK: docs/school_study_group/06-copy-from-previous-term.md
    tour.register(
        "ssi_school_academic_school_study_group_copy",
        {test: true, url: "/web"},
        [].concat(
            openConfigurationMenu(
                "ssi_school_academic.copy_study_group_from_previous_term_menu"
            ),
            pickMany2one("source_term_id", "TOUR SG Copy Term"),
            pickMany2one("target_term_id", "TOUR SG Copy Next Term"),
            [
                {
                    content: "The source groups are offered",
                    trigger: ".o_field_many2manytags[name='study_group_ids'] .badge",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Click Copy",
                    trigger: ".modal-footer button[name='action_copy']",
                },
                resultIsShown(),
            ]
        )
    );

    // IK: docs/school_study_group/07-add-members.md
    tour.register(
        "ssi_school_academic_school_study_group_add_members",
        {test: true, url: "/web"},
        [].concat(openGroup("Member"), [
            {
                content: "Click Add Members",
                trigger:
                    ".o_statusbar_buttons button[name='action_add_members']:enabled",
                extra_trigger: ".o_form_view",
            },
            {
                content: "Open the Subject Choices dropdown",
                trigger:
                    ".o_field_many2manytags[name='choice_ids'] input.ui-autocomplete-input",
                extra_trigger: ".modal",
                run: "text TOUR SG Member Subject",
            },
            {
                content: "Pick the subject choice",
                trigger:
                    ".ui-autocomplete:visible .ui-menu-item a:contains(TOUR SG Member Subject)",
                in_modal: false,
            },
            {
                content: "Click Add",
                trigger: ".modal-footer button[name='action_add']",
                extra_trigger: ".o_field_many2manytags[name='choice_ids'] .badge",
            },
            {
                content: "The student is listed as a member",
                trigger:
                    ".o_field_x2many[name='member_ids'] .o_data_row:contains(TOUR SG Member Student)",
                extra_trigger: "body:not(:has(.modal))",
                run: function () {
                    // Assertion only.
                },
            },
        ])
    );
});
