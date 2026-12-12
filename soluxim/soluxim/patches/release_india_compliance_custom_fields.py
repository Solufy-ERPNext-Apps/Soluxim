import frappe

INDIA_COMPLIANCE_COMPANY_FIELDS = (
	"pan",
	"tax_details_section",
	"gstin",
	"tax_details_column_break",
	"gst_category",
	"default_gst_rate",
	"default_customs_expense_account",
	"default_customs_payable_account",
	"default_gst_expense_account",
	"print_options",
	"show_physical_signature",
	"logo_for_printing",
	"bank_details_for_printing",
	"registration_details_for_printing",
)


def execute():
	"""Soluxim used to re-declare India Compliance's Company fields under its own module, so
	uninstalling Soluxim would drop them. Hand them back and remove an empty column break."""
	custom_field = frappe.qb.DocType("Custom Field")
	(
		frappe.qb.update(custom_field)
		.set(custom_field.module, None)
		.where(custom_field.dt == "Company")
		.where(custom_field.fieldname.isin(INDIA_COMPLIANCE_COMPANY_FIELDS))
		.where(custom_field.module == "Soluxim")
	).run()
	frappe.delete_doc_if_exists("Custom Field", "Sales Invoice Item-custom_column_break_88czh")
