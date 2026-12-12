from unittest.mock import MagicMock, patch

import frappe
from frappe.tests import IntegrationTestCase

from soluxim.soluxim.customization.sales_invoice.journal_entries import (
	DUTY_DRAWBACK_ACCOUNTS,
	ExportJournalEntries,
)

COMPANY_ACCOUNTS = {
	"custom_export_reverse_charge_account": "IGST Refund Receivable",
	"custom_duty_drawback_income_account": "Drawback Income",
	"custom_duty_drawback_receivable_account": "Drawback Receivable",
	"custom_duty_drawback_cost_center": "Main",
}


def make_invoice(**values):
	invoice = frappe._dict(
		name="SINV-TEST-1",
		company="_Test Company",
		company_gstin="24AAQCA8719H1ZC",
		customer="_Test Customer",
		posting_date="2026-04-01",
		due_date="2026-05-01",
		debit_to="Debtors USD",
		currency="USD",
		company_currency="INR",
		party_account_currency="USD",
		conversion_rate=85,
		taxes=[],
	)
	invoice.update(values)
	invoice.taxes = [frappe._dict(row) for row in invoice.taxes]
	return invoice


def get_company_value(doctype, name, fields, as_dict=False):
	if isinstance(fields, str):
		return COMPANY_ACCOUNTS.get(fields)
	return frappe._dict({field: COMPANY_ACCOUNTS.get(field) for field in fields})


class TestExportJournalEntries(IntegrationTestCase):
	def test_igst_row_is_found_by_tax_type_not_position(self):
		invoice = make_invoice(
			taxes=[
				{"gst_tax_type": None, "tax_amount": 50, "custom_is_freight_income_account": 1},
				{"gst_tax_type": "igst", "tax_amount": 18, "base_tax_amount": 1530},
			]
		)
		self.assertEqual(ExportJournalEntries(invoice).igst_row.base_tax_amount, 1530)

	def test_no_igst_row_for_export_under_lut(self):
		invoice = make_invoice(taxes=[{"gst_tax_type": None, "tax_amount": 50}])
		self.assertIsNone(ExportJournalEntries(invoice).igst_row)

	@patch.object(frappe, "get_cached_value", side_effect=get_company_value)
	def test_igst_refund_in_foreign_currency_debtor(self, _):
		invoice = make_invoice()
		igst_row = frappe._dict(tax_amount=18, base_tax_amount=1530)
		entry = ExportJournalEntries(invoice).get_igst_refund_entry(igst_row)

		customer, refund = entry.accounts
		self.assertEqual(entry.voucher_type, "Journal Entry")
		self.assertEqual((customer.credit_in_account_currency, customer.exchange_rate), (18, 85))
		self.assertEqual((customer.reference_type, customer.reference_name), ("Sales Invoice", "SINV-TEST-1"))
		self.assertEqual((refund.account, refund.debit_in_account_currency), ("IGST Refund Receivable", 1530))

	@patch.object(frappe, "get_cached_value", side_effect=get_company_value)
	def test_igst_refund_in_company_currency_debtor(self, _):
		invoice = make_invoice(party_account_currency="INR", debit_to="Debtors")
		entry = ExportJournalEntries(invoice).get_igst_refund_entry(
			frappe._dict(tax_amount=18, base_tax_amount=1530)
		)

		customer = entry.accounts[0]
		self.assertEqual((customer.credit_in_account_currency, customer.exchange_rate), (1530, 1))

	@patch.object(frappe, "get_cached_value", side_effect=get_company_value)
	def test_duty_drawback_entry(self, _):
		entry = ExportJournalEntries(make_invoice()).get_incentive_entry(
			"Duty Drawback Entry", 1700, DUTY_DRAWBACK_ACCOUNTS
		)

		income, receivable = entry.accounts
		self.assertEqual(entry.voucher_type, "Duty Drawback Entry")
		self.assertEqual(entry.company_gstin, "24AAQCA8719H1ZC")
		self.assertEqual((income.account, income.credit_in_account_currency), ("Drawback Income", 1700))
		self.assertEqual(
			(receivable.account, receivable.debit_in_account_currency), ("Drawback Receivable", 1700)
		)
		self.assertEqual({income.cost_center, receivable.cost_center}, {"Main"})

	def test_missing_company_account_fails(self):
		with patch.object(frappe, "get_cached_value", return_value=frappe._dict()):
			with self.assertRaises(frappe.ValidationError):
				ExportJournalEntries(make_invoice()).get_incentive_entry(
					"Duty Drawback Entry", 1700, DUTY_DRAWBACK_ACCOUNTS
				)

	def test_cancel_all_cancels_igst_refund_too(self):
		invoice = make_invoice(
			custom_igst_refund_jv="JV-1", custom_duty_drawback_jv="JV-2", custom_rodtep_jv="JV-3"
		)
		entries = {name: MagicMock() for name in ("JV-1", "JV-2", "JV-3")}
		docstatus = {"JV-1": 1, "JV-2": 1, "JV-3": 2}

		with (
			patch.object(frappe.db, "get_value", side_effect=lambda doctype, name, field: docstatus[name]),
			patch.object(frappe, "get_doc", side_effect=lambda doctype, name: entries[name]),
		):
			ExportJournalEntries(invoice).cancel_all()

		entries["JV-1"].cancel.assert_called_once()
		entries["JV-2"].cancel.assert_called_once()
		entries["JV-3"].cancel.assert_not_called()
