from erpnext.accounts.party import validate_due_date
from erpnext.controllers.accounts_controller import get_discount_date, get_due_date
from frappe.utils import flt, getdate


class BLDatePaymentTerms:
	"""Sales Invoice extension: payment terms run from the Bill of Lading date when one is set."""

	def set_payment_schedule(self):
		super().set_payment_schedule()
		if self.custom_bl_date:
			self.set_due_dates_from_bl_date()

	def set_due_dates_from_bl_date(self):
		for term in self.get("payment_schedule"):
			if not term.due_date_based_on:
				continue
			term.due_date = max(getdate(get_due_date(term, self.custom_bl_date)), getdate(self.posting_date))
			if flt(term.discount) and term.discount_validity_based_on:
				term.discount_date = get_discount_date(term, self.custom_bl_date)
		self.set_due_date()

	def validate_due_date(self):
		if not self.custom_bl_date or self.get("is_pos"):
			return super().validate_due_date()

		validate_due_date(
			posting_date=self.posting_date,
			due_date=self.due_date,
			bill_date=self.custom_bl_date,
			template_name=self.payment_terms_template,
			doctype=self.doctype,
		)
