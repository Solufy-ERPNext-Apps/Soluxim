from unittest.mock import patch

import frappe
from frappe.tests import UnitTestCase

from soluxim.soluxim.customization.sales_invoice import sales_invoice


class FakeInvoice:
	"""Attribute access like a Document; a dict would shadow `items` with dict.items."""

	def __init__(self, **values):
		self.__dict__.update(values)

	def get(self, key, default=None):
		return getattr(self, key, default)


def make_invoice(**values):
	defaults = {
		"company": "_Test Company",
		"gst_category": "Overseas",
		"customer_address": None,
		"is_opening": "No",
		"total_qty": 0,
		"taxes": [],
		"items": [],
	}
	invoice = FakeInvoice(**(defaults | values))
	invoice.items = [frappe._dict(row) for row in invoice.items]
	invoice.taxes = [frappe._dict(row) for row in invoice.taxes]
	return invoice


class TestSalesInvoiceCalculations(UnitTestCase):
	def test_package_totals(self):
		invoice = make_invoice(
			items=[
				{"qty": 100, "custom_tare_weight": 5, "custom_no_of_packages": 4},
				{"qty": 50, "custom_tare_weight": 2, "custom_no_of_packages": 2},
			]
		)
		sales_invoice.set_package_totals(invoice)

		self.assertEqual([item.custom_gross_wt for item in invoice.items], [105, 52])
		self.assertEqual(invoice.custom_total_gross_weight, 157)
		self.assertEqual(invoice.custom_total_tare_weight, 7)
		self.assertEqual(invoice.custom_total_packages, 6)

	def test_export_incentives_on_fob_value(self):
		invoice = make_invoice(
			items=[
				{
					"amount": 1000,
					"base_amount": 85000,
					"custom_duty_drawback_rate": 2,
					"custom_rodtep_rate": 1,
				}
			]
		)
		sales_invoice.set_export_incentives(invoice)

		item = invoice.items[0]
		self.assertEqual((item.fob_value, item.base_fob_value), (1000, 85000))
		self.assertEqual(item.custom_duty_drawback_amount_company_currency, 1700)
		self.assertEqual(item.custom_rodtep_amount_company_currency, 850)
		self.assertEqual((invoice.total_fob_value, invoice.base_total_fob_value), (1000, 85000))
		self.assertEqual((invoice.total_duty_drawback, invoice.total_rodtep), (1700, 850))

	def test_export_incentives_reset_when_not_export(self):
		invoice = make_invoice(
			gst_category="Registered Regular",
			total_duty_drawback=500,
			items=[{"amount": 1000, "base_amount": 1000, "custom_duty_drawback_rate": 2, "fob_value": 1000}],
		)
		sales_invoice.set_export_incentives(invoice)

		self.assertEqual(invoice.items[0].fob_value, 0)
		self.assertEqual(invoice.total_duty_drawback, 0)

	def test_overseas_customer_with_indian_address_is_not_export(self):
		invoice = make_invoice(customer_address="Some Address")
		with patch.object(frappe.db, "get_value", return_value="India"):
			self.assertFalse(sales_invoice.is_export_invoice(invoice))
		with patch.object(frappe.db, "get_value", return_value="Germany"):
			self.assertTrue(sales_invoice.is_export_invoice(invoice))

	def test_rate_with_freight_spreads_freight_rows_only(self):
		invoice = make_invoice(
			total_qty=4,
			taxes=[
				{"tax_amount": 40, "custom_is_freight_income_account": 1},
				{"tax_amount": 999, "custom_is_freight_income_account": 0},
			],
			items=[{"rate": 10, "qty": 4}],
		)
		sales_invoice.set_rate_with_freight(invoice)

		self.assertEqual(invoice.items[0].custom_rate_with_freight, 20)
		self.assertEqual(invoice.items[0].custom_amount_with_freight, 80)

	def test_rate_with_freight_without_freight_is_the_rate(self):
		invoice = make_invoice(total_qty=2, items=[{"rate": 10, "qty": 2, "custom_rate_with_freight": 99}])
		sales_invoice.set_rate_with_freight(invoice)

		self.assertEqual(invoice.items[0].custom_rate_with_freight, 10)


class TestExportIncomeAccount(UnitTestCase):
	def set_accounts(self, invoice):
		with patch.object(frappe, "get_cached_value", return_value=("Export Sales", "Sales")):
			sales_invoice.set_export_income_account(invoice)

	def test_overseas_invoice_books_export_income(self):
		invoice = make_invoice(items=[{"income_account": "Item Group Sales"}])
		self.set_accounts(invoice)
		self.assertEqual(invoice.items[0].income_account, "Export Sales")

	def test_domestic_invoice_keeps_item_income_account(self):
		invoice = make_invoice(
			gst_category="Registered Regular", items=[{"income_account": "Item Group Sales"}]
		)
		self.set_accounts(invoice)
		self.assertEqual(invoice.items[0].income_account, "Item Group Sales")

	def test_domestic_invoice_drops_export_income_account(self):
		invoice = make_invoice(gst_category="Registered Regular", items=[{"income_account": "Export Sales"}])
		self.set_accounts(invoice)
		self.assertEqual(invoice.items[0].income_account, "Sales")

	def test_opening_invoice_is_left_alone(self):
		invoice = make_invoice(is_opening="Yes", items=[{"income_account": "Item Group Sales"}])
		self.set_accounts(invoice)
		self.assertEqual(invoice.items[0].income_account, "Item Group Sales")
