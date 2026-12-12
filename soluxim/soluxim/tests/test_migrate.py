import frappe
from frappe.tests import IntegrationTestCase

from soluxim.migrate import (
	JOURNAL_ENTRY_VOUCHER_TYPES,
	add_journal_entry_voucher_types,
	create_property_setters,
	read_definitions,
)


class TestMigrate(IntegrationTestCase):
	def test_voucher_types_keep_erpnext_options(self):
		add_journal_entry_voucher_types()
		add_journal_entry_voucher_types()

		frappe.clear_cache(doctype="Journal Entry")
		options = frappe.get_meta("Journal Entry").get_field("voucher_type").options.split("\n")
		self.assertIn("Journal Entry", options)
		self.assertIn("Exchange Rate Revaluation", options)
		for voucher_type in JOURNAL_ENTRY_VOUCHER_TYPES:
			self.assertEqual(options.count(voucher_type), 1)

	def test_property_setters_apply_twice(self):
		definitions = read_definitions("property_setter")
		create_property_setters(definitions)
		create_property_setters(definitions)

		self.assertEqual(frappe.get_meta("Sales Invoice").track_changes, 1)
		self.assertNotIn("field_order", {row["property"] for rows in definitions.values() for row in rows})

	def test_no_india_compliance_fields_redeclared(self):
		company_fields = {row["fieldname"] for row in read_definitions("custom_fields")["Company"]}
		self.assertFalse(company_fields & {"gstin", "pan", "gst_category", "logo_for_printing"})
