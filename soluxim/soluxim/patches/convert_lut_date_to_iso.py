import frappe
from frappe.utils import getdate


def execute():
	"""LUT Details.date moves from Data to Date: rewrite typed dates as ISO before the column changes."""
	if not frappe.db.has_column("LUT Details", "date"):
		return

	date_format = frappe.db.get_single_value("System Settings", "date_format") or ""
	parse_day_first = date_format.startswith("dd")
	rows = frappe.get_all("LUT Details", filters={"date": ("is", "set")}, fields=["name", "date"])

	for row in rows:
		try:
			date = getdate(row.date, parse_day_first=parse_day_first)
		except frappe.ValidationError:
			date = None
		if not date:
			frappe.throw(
				f"LUT Details {row.name}: cannot read date {row.date!r}. Fix it, then migrate again."
			)
		frappe.db.set_value("LUT Details", row.name, "date", date.isoformat(), update_modified=False)
