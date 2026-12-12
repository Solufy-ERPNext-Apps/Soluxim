import frappe


def get_company_bank_account(company):
	"""The company's default Bank Account, with the bank's SWIFT code and address, for export print formats."""
	bank_account = frappe.db.get_value(
		"Bank Account",
		{"company": company, "is_company_account": 1, "is_default": 1, "disabled": 0},
		["name", "account_name", "account_type", "bank", "bank_account_no", "branch_code", "iban"],
		as_dict=True,
	)
	if not bank_account:
		return None

	bank_account.swift_number = frappe.db.get_value("Bank", bank_account.bank, "swift_number")
	address_name = frappe.db.get_value(
		"Dynamic Link",
		{"link_doctype": "Bank Account", "link_name": bank_account.name, "parenttype": "Address"},
		"parent",
	)
	bank_account.address = (
		frappe.db.get_value(
			"Address",
			address_name,
			["address_line1", "address_line2", "city", "state", "pincode", "country"],
			as_dict=True,
		)
		if address_name
		else None
	)
	return bank_account
