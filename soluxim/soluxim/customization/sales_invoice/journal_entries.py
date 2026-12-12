import frappe
from frappe import _
from frappe.utils import flt

DUTY_DRAWBACK_ACCOUNTS = {
	"income": "custom_duty_drawback_income_account",
	"receivable": "custom_duty_drawback_receivable_account",
	"cost_center": "custom_duty_drawback_cost_center",
}
RODTEP_ACCOUNTS = {
	"income": "custom_rodtep_income_account",
	"receivable": "custom_rodtep_receivable_account",
	"cost_center": "custom_rodtep_cost_center",
}


def make_journal_entries(doc, method=None):
	if doc.gst_category == "Overseas":
		ExportJournalEntries(doc).make_all()


def cancel_journal_entries(doc, method=None):
	ExportJournalEntries(doc).cancel_all()


class ExportJournalEntries:
	"""Journal entries an export Sales Invoice books on submit: IGST refund, Duty Drawback and RoDTEP."""

	link_fields = ("custom_igst_refund_jv", "custom_duty_drawback_jv", "custom_rodtep_jv")

	def __init__(self, invoice):
		self.invoice = invoice

	def make_all(self):
		if igst_row := self.igst_row:
			self.submit(self.get_igst_refund_entry(igst_row), "custom_igst_refund_jv")
		if flt(self.invoice.total_duty_drawback) > 0:
			entry = self.get_incentive_entry(
				"Duty Drawback Entry", self.invoice.total_duty_drawback, DUTY_DRAWBACK_ACCOUNTS
			)
			self.submit(entry, "custom_duty_drawback_jv")
		if flt(self.invoice.total_rodtep) > 0:
			entry = self.get_incentive_entry("RoDTEP Entry", self.invoice.total_rodtep, RODTEP_ACCOUNTS)
			self.submit(entry, "custom_rodtep_jv")

	def cancel_all(self):
		for fieldname in self.link_fields:
			name = self.invoice.get(fieldname)
			if name and frappe.db.get_value("Journal Entry", name, "docstatus") == 1:
				frappe.get_doc("Journal Entry", name).cancel()
				frappe.msgprint(_("Journal Entry {0} cancelled.").format(name), alert=True)

	@property
	def igst_row(self):
		return next(
			(tax for tax in self.invoice.get("taxes") if tax.gst_tax_type == "igst" and flt(tax.tax_amount)),
			None,
		)

	def get_igst_refund_entry(self, igst_row):
		"""Moves the IGST charged to the customer onto the export reverse charge account."""
		invoice = self.invoice
		refund_account = frappe.get_cached_value(
			"Company", invoice.company, "custom_export_reverse_charge_account"
		)
		if not refund_account:
			frappe.throw(_("Please set Export Reverse Charge Account in Company {0}").format(invoice.company))

		in_company_currency = invoice.party_account_currency == invoice.company_currency
		customer_row = {
			"account": invoice.debit_to,
			"party_type": "Customer",
			"party": invoice.customer,
			"credit_in_account_currency": igst_row.base_tax_amount
			if in_company_currency
			else igst_row.tax_amount,
			"exchange_rate": 1 if in_company_currency else invoice.conversion_rate,
			"reference_type": "Sales Invoice",
			"reference_name": invoice.name,
			"reference_due_date": invoice.due_date,
		}
		refund_row = {"account": refund_account, "debit_in_account_currency": igst_row.base_tax_amount}
		remark = _("IGST Refund against {0} for {1}").format(invoice.name, invoice.customer)
		return self.get_entry("Journal Entry", remark, [customer_row, refund_row], multi_currency=1)

	def get_incentive_entry(self, voucher_type, amount, account_fields):
		accounts = frappe.get_cached_value(
			"Company", self.invoice.company, list(account_fields.values()), as_dict=True
		)
		for fieldname in account_fields.values():
			if not accounts.get(fieldname):
				label = frappe.get_meta("Company").get_label(fieldname)
				frappe.throw(_("Please set {0} in Company {1}").format(_(label), self.invoice.company))

		cost_center = accounts[account_fields["cost_center"]]
		rows = [
			{
				"account": accounts[account_fields["income"]],
				"credit_in_account_currency": amount,
				"cost_center": cost_center,
			},
			{
				"account": accounts[account_fields["receivable"]],
				"debit_in_account_currency": amount,
				"cost_center": cost_center,
			},
		]

		remark = _("{0} against {1} for {2}").format(
			_(voucher_type), self.invoice.name, self.invoice.customer
		)
		return self.get_entry(voucher_type, remark, rows)

	def get_entry(self, voucher_type, remark, accounts, multi_currency=0):
		invoice = self.invoice
		return frappe.get_doc(
			{
				"doctype": "Journal Entry",
				"voucher_type": voucher_type,
				"posting_date": invoice.posting_date,
				"company": invoice.company,
				"company_gstin": invoice.company_gstin,
				"cheque_no": invoice.name,
				"cheque_date": invoice.posting_date,
				"user_remark": remark,
				"multi_currency": multi_currency,
				"accounts": accounts,
			}
		)

	def submit(self, entry, link_field):
		entry.insert()
		entry.submit()
		self.invoice.db_set(link_field, entry.name)
		frappe.msgprint(_("Journal Entry {0} created.").format(entry.name), alert=True)
