import datetime

import frappe
from frappe.tests import IntegrationTestCase

from soluxim.soluxim.customization.sales_invoice.payment_terms import BLDatePaymentTerms

TEMPLATE = "_Test Soluxim 30 Days"


def make_invoice(bl_date=None, due_date="2026-05-01"):
	invoice = frappe.new_doc("Sales Invoice")
	invoice.update(
		{
			"posting_date": "2026-04-01",
			"custom_bl_date": bl_date,
			"due_date": due_date,
			"payment_terms_template": TEMPLATE,
		}
	)
	invoice.append(
		"payment_schedule",
		{"due_date": due_date, "due_date_based_on": "Day(s) after invoice date", "credit_days": 30},
	)
	return invoice


class TestBLDatePaymentTerms(IntegrationTestCase):
	def setUp(self):
		if not frappe.db.exists("Payment Terms Template", TEMPLATE):
			frappe.get_doc(
				doctype="Payment Terms Template",
				template_name=TEMPLATE,
				terms=[
					{
						"invoice_portion": 100,
						"due_date_based_on": "Day(s) after invoice date",
						"credit_days": 30,
					}
				],
			).insert()

	def test_sales_invoice_is_extended(self):
		self.assertIsInstance(frappe.new_doc("Sales Invoice"), BLDatePaymentTerms)

	def test_due_dates_run_from_bl_date(self):
		invoice = make_invoice(bl_date="2026-04-10")
		invoice.set_due_dates_from_bl_date()

		self.assertEqual(invoice.payment_schedule[0].due_date, datetime.date(2026, 5, 10))
		self.assertEqual(invoice.due_date, datetime.date(2026, 5, 10))

	def test_due_date_never_before_posting_date(self):
		invoice = make_invoice(bl_date="2026-01-01")
		invoice.set_due_dates_from_bl_date()

		self.assertEqual(invoice.payment_schedule[0].due_date, datetime.date(2026, 4, 1))

	def test_due_date_from_bl_date_passes_template_check(self):
		make_invoice(bl_date="2026-04-10", due_date="2026-05-10").validate_due_date()

	def test_due_date_past_template_still_fails_without_bl_date(self):
		frappe.set_user("Administrator")
		invoice = make_invoice(due_date="2026-05-10")
		settings_role = frappe.get_single_value("Accounts Settings", "credit_controller")
		if settings_role in frappe.get_roles():
			self.skipTest("Credit Controller may exceed credit days")
		with self.assertRaises(frappe.ValidationError):
			invoice.validate_due_date()
