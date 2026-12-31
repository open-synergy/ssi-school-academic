# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
"""Helpers for the display name of models without a ``name`` field."""

from odoo.osv import expression


def join_name_parts(*parts):
    """Join the parts of a display name, leaving out the empty ones.

    :param parts: texts in display order; ``False`` and empty texts are
        skipped together with their separator
    :return: the parts joined with `` - ``
    :rtype: str
    """
    return " - ".join(part for part in parts if part)


def name_search_on_fields(
    model, field_paths, name, args, operator, limit, name_get_uid
):
    """Search records whose text matches in any of the given fields.

    :param model: recordset of the model being searched
    :param list field_paths: field names or dotted paths, combined with OR
    :param str name: text typed by the user
    :param list args: extra domain
    :param str operator: comparison operator, not a negative one
    :param int limit: maximum number of results
    :param int name_get_uid: user used to check the access rights
    :return: ids of the matching records
    """
    domain = expression.OR([[(path, operator, name)] for path in field_paths])
    return model._search(
        expression.AND([domain, args or []]),
        limit=limit,
        access_rights_uid=name_get_uid,
    )
