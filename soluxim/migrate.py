import json
from pathlib import Path

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

MODULE_PATH = Path(__file__).parent / "soluxim"
JOURNAL_ENTRY_VOUCHER_TYPES = ("Duty Drawback Entry", "RoDTEP Entry")


def after_migrate():
	create_custom_fields(read_definitions("custom_fields"))
	create_property_setters(read_definitions("property_setter"))
	add_journal_entry_voucher_types()


def read_definitions(folder):
	"""Merge every {doctype: [rows]} JSON file in a module folder."""
	definitions = {}
	for path in sorted((MODULE_PATH / folder).glob("*.json")):
		for doctype, rows in json.loads(path.read_text()).items():
			definitions.setdefault(doctype, []).extend(rows)
	return definitions


def create_property_setters(definitions):
	for rows in definitions.values():
		for row in rows:
			setter = dict(row, fieldname=row.get("field_name"))
			frappe.make_property_setter(setter, is_system_generated=False, module="Soluxim")


def add_journal_entry_voucher_types():
	"""Append Soluxim's voucher types to the options ERPNext ships, so new ERPNext types stay visible."""
	standard = frappe.db.get_value(
		"DocField", {"parent": "Journal Entry", "fieldname": "voucher_type"}, "options"
	)
	options = standard.split("\n")
	options += [name for name in JOURNAL_ENTRY_VOUCHER_TYPES if name not in options]
	setter = {
		"doctype": "Journal Entry",
		"doctype_or_field": "DocField",
		"fieldname": "voucher_type",
		"property": "options",
		"property_type": "Text",
		"value": "\n".join(options),
	}
	frappe.make_property_setter(setter, is_system_generated=False, module="Soluxim")
