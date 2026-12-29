// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_academic_sub_subject.school_sub_subject_tour", function (
    require
) {
    "use strict";

    var tour = require("web_tour.tour");

    // Flow 1 of every school_sub_subject IK: "Open the School >
    // Configuration > Subject & Scoring > Sub Subjects menu." "Subject &
    // Scoring" is a level-3 grouping menuitem without action, so 14.0
    // renders it as a dropdown header: there is no step for it.
    function openSubSubjectList() {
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
                content: "Open the Sub Subjects menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school_academic_sub_subject.school_sub_subject_menu"]',
            },
            {
                content: "Sub Subjects list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Sub Subjects)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only.
                },
            },
        ];
    }

    function rowSelector(name) {
        return ".o_data_row:has(.o_data_cell.o_list_char[title='" + name + "'])";
    }

    // IK: docs/school_sub_subject/01-create.md
    tour.register(
        "ssi_school_academic_sub_subject_school_sub_subject_create",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Sub Subjects menu.
            openSubSubjectList(),
            [
                // Flow 2 -- Click the New button. (14.0: "Create")
                {
                    content: "Click New",
                    trigger: ".o_list_button_add",
                    extra_trigger: ".o_list_view",
                },
                // Flow 3 -- Fill in Name, Code and Subject.
                {
                    content: "Fill in the Name",
                    trigger: ".o_field_widget[name='name']",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: "text TOUR Sub Subject Create",
                },
                {
                    content: "Fill in the Code",
                    trigger: ".o_field_widget[name='code']",
                    run: "text /",
                },
                {
                    content: "Fill in the Subject",
                    trigger: ".o_field_many2one[name='subject_id'] input",
                    run: "text TOUR Sub Subject Parent",
                },
                {
                    content: "Pick the Subject from the dropdown",
                    trigger:
                        ".ui-autocomplete .ui-menu-item a:contains(TOUR Sub Subject Parent)",
                    in_modal: false,
                },
                // Flow 4 -- Click Save.
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },
                // Post-Condition -- a new Sub Subject is created.
                {
                    content: "Record is saved",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(TOUR Sub Subject Create)",
                    extra_trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_sub_subject/02-edit.md
    tour.register(
        "ssi_school_academic_sub_subject_school_sub_subject_edit",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Sub Subjects menu.
            openSubSubjectList(),
            [
                // Flow 2 -- Open the record and click Edit.
                {
                    content: "Open the record",
                    trigger:
                        rowSelector("TOUR Sub Subject Edit") + " .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Click the Edit button",
                    trigger: ".o_form_button_edit",
                },
                // Flow 3 -- Change the Name.
                {
                    content: "Change the Name",
                    trigger: ".o_field_widget[name='name']",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: "text TOUR Sub Subject Edit Changed",
                },
                // Flow 4 -- Click Save.
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },
                // Post-Condition -- the record is updated.
                {
                    content: "Record is updated",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(TOUR Sub Subject Edit Changed)",
                    extra_trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_sub_subject/03-archive.md
    tour.register(
        "ssi_school_academic_sub_subject_school_sub_subject_archive",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Sub Subjects menu.
            openSubSubjectList(),
            [
                // Flow 2 -- Select the record to archive.
                {
                    content: "Select the record",
                    trigger:
                        rowSelector("TOUR Sub Subject Archive") +
                        " .o_list_record_selector input",
                    run: "click",
                },
                // Flow 3 -- Click Action > Archive.
                {
                    content: "Open the Action menu",
                    trigger: ".o_cp_action_menus button:contains(Action)",
                },
                {
                    content: "Click Archive",
                    trigger: ".o_cp_action_menus .o_menu_item a",
                    run: function () {
                        var $archive = $(".o_cp_action_menus .o_menu_item a").filter(
                            function () {
                                return $(this).text().trim() === "Archive";
                            }
                        );
                        $archive[0].click();
                    },
                },
                // Flow 4 -- Click OK to confirm.
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                // Post-Condition -- the record leaves the default list.
                {
                    content: "Record is archived",
                    trigger:
                        ".o_list_view:not(:has(.o_data_cell[title='TOUR Sub Subject Archive']))",
                    extra_trigger: "body:not(:has(.modal))",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );
});
