import unittest

import frappe
from frappe.tests import IntegrationTestCase

from soluxim.soluxim.customization.print_format import get_company_bank_account


class TestCompanyBankAccount(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		asset_group = frappe.db.get_value(
			"Account", {"root_type": "Asset", "is_group": 1}, ["name", "company"], as_dict=True
		)
		if not asset_group:
			raise unittest.SkipTest("Needs a company with a chart of accounts")
		cls.company = asset_group.company

		ledger = frappe.get_doc(
			doctype="Account",
			account_name="_Test Soluxim Bank Ledger",
			parent_account=asset_group.name,
			company=cls.company,
			account_type="Bank",
		).insert()
		frappe.db.set_value("Bank Account", {"company": cls.company, "is_default": 1}, "is_default", 0)
		bank = frappe.get_doc(
			doctype="Bank", bank_name="_Test Soluxim Bank", swift_number="SOLXINBB"
		).insert()
		cls.bank_account = frappe.get_doc(
			doctype="Bank Account",
			account_name="_Test Soluxim Current",
			bank=bank.name,
			company=cls.company,
			account=ledger.name,
			is_company_account=1,
			is_default=1,
			bank_account_no="000123456789",
			branch_code="SOLX0000001",
		).insert()
		frappe.get_doc(
			doctype="Address",
			address_title="_Test Soluxim Bank",
			address_line1="1 Port Road",
			city="Mumbai",
			state="Maharashtra",
			pincode="400001",
			country="India",
			links=[{"link_doctype": "Bank Account", "link_name": cls.bank_account.name}],
		).insert()

	def test_default_company_bank_account(self):
		bank = get_company_bank_account(self.company)

		self.assertEqual(bank.name, self.bank_account.name)
		self.assertEqual((bank.branch_code, bank.swift_number), ("SOLX0000001", "SOLXINBB"))
		self.assertEqual(bank.address.city, "Mumbai")

	def test_no_default_bank_account(self):
		self.bank_account.db_set("is_default", 0)
		self.addCleanup(self.bank_account.db_set, "is_default", 1)

		self.assertIsNone(get_company_bank_account(self.company))
