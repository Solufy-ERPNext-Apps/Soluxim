import frappe
from frappe.utils import flt


def validate(doc, method=None):
	set_package_totals(doc)
	set_export_incentives(doc)
	set_export_income_account(doc)
	set_rate_with_freight(doc)


def set_package_totals(doc):
	doc.custom_total_gross_weight = 0
	doc.custom_total_tare_weight = 0
	doc.custom_total_packages = 0

	for item in doc.items:
		item.custom_gross_wt = flt(item.qty) + flt(item.custom_tare_weight)
		doc.custom_total_gross_weight += flt(item.custom_gross_wt)
		doc.custom_total_tare_weight += flt(item.custom_tare_weight)
		doc.custom_total_packages += flt(item.custom_no_of_packages)


def set_export_incentives(doc):
	"""FOB value per item, and Duty Drawback and RoDTEP on it; all zero when not an export."""
	is_export = is_export_invoice(doc)
	doc.total_fob_value = doc.base_total_fob_value = 0
	doc.total_duty_drawback = doc.total_rodtep = 0

	for item in doc.items:
		item.fob_value = flt(item.amount) if is_export else 0
		item.base_fob_value = flt(item.base_amount) if is_export else 0
		item.custom_duty_drawback_amount_company_currency = get_percent(
			item.base_fob_value, item.custom_duty_drawback_rate
		)
		item.custom_rodtep_amount_company_currency = get_percent(item.base_fob_value, item.custom_rodtep_rate)

		doc.total_fob_value += item.fob_value
		doc.base_total_fob_value += item.base_fob_value
		doc.total_duty_drawback += item.custom_duty_drawback_amount_company_currency
		doc.total_rodtep += item.custom_rodtep_amount_company_currency


def is_export_invoice(doc):
	if doc.gst_category != "Overseas":
		return False

	country = (
		frappe.db.get_value("Address", doc.customer_address, "country") if doc.customer_address else None
	)
	return country != "India"


def set_export_income_account(doc):
	"""Overseas invoices book to the company's export income account."""
	if doc.is_opening == "Yes":
		return

	export_account, default_account = frappe.get_cached_value(
		"Company", doc.company, ["custom_default_export_income_account", "default_income_account"]
	)
	if not export_account:
		return

	for item in doc.items:
		if doc.gst_category == "Overseas":
			item.income_account = export_account
		elif item.income_account == export_account:
			item.income_account = default_account


def set_rate_with_freight(doc):
	"""Spread freight tax rows evenly over the invoiced quantity."""
	total_qty = flt(doc.total_qty)
	freight = sum(flt(tax.tax_amount) for tax in doc.get("taxes") if tax.custom_is_freight_income_account)
	freight_per_qty = round(freight / total_qty, 4) if total_qty else 0

	for item in doc.items:
		item.custom_rate_with_freight = round(flt(item.rate) + freight_per_qty, 4)
		item.custom_amount_with_freight = round(item.custom_rate_with_freight * flt(item.qty), 4)


def get_percent(amount, rate):
	return flt(amount) * flt(rate) / 100
