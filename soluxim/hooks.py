app_name = "soluxim"
app_title = "Soluxim"
app_publisher = "Dhruvi Soliya"
app_description = "Soluxim"
app_email = "dhruvi@solufy.in"
app_license = "mit"

required_apps = ["erpnext", "india_compliance"]

after_migrate = "soluxim.migrate.after_migrate"

doctype_js = {"Sales Invoice": "soluxim/customization/sales_invoice/sales_invoice.js"}

jinja = {"methods": ["soluxim.soluxim.customization.print_format.get_company_bank_account"]}

extend_doctype_class = {
	"Sales Invoice": ["soluxim.soluxim.customization.sales_invoice.payment_terms.BLDatePaymentTerms"]
}

doc_events = {
	"Sales Invoice": {
		"validate": "soluxim.soluxim.customization.sales_invoice.sales_invoice.validate",
		"on_submit": "soluxim.soluxim.customization.sales_invoice.journal_entries.make_journal_entries",
		"on_cancel": "soluxim.soluxim.customization.sales_invoice.journal_entries.cancel_journal_entries",
	}
}
