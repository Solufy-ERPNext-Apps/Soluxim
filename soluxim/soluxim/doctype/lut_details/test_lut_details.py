# Copyright (c) 2025, Dhruvi Soliya and Contributors
# See license.txt

import datetime

import frappe
from frappe.tests import IntegrationTestCase


class TestLUTDetails(IntegrationTestCase):
	def test_lut_number_keeps_letters_and_date_is_a_date(self):
		lut = frappe.get_doc(
			doctype="LUT Details", lut_no="AD240324000123X", date="2025-04-01", valid_up_to="2026-03-31"
		).insert()

		saved = frappe.db.get_value("LUT Details", lut.name, ["lut_no", "date"], as_dict=True)
		self.assertEqual(saved.lut_no, "AD240324000123X")
		self.assertEqual(saved.date, datetime.date(2025, 4, 1))
