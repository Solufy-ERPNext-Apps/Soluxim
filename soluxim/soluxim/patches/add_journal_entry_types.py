import frappe

def execute():
    try:
        docfield = frappe.get_doc("DocField", {"parent": "Journal Entry", "fieldname": "voucher_type"})
        options = docfield.options.split("\n") if docfield.options else []

        updated = False

        if "Duty Drawback Entry" not in options:
            options.append("Duty Drawback Entry")
            updated = True

        if "RODTEP Entry" not in options:
            options.append("RODTEP Entry")
            updated = True

        if updated:
            docfield.options = "\n".join(options)
            docfield.save()
            frappe.clear_cache(doctype="Journal Entry")
            frappe.logger().info("Successfully added 'Duty Drawback Entry' and 'RODTEP Entry' to Journal Entry.entry_type")
        else:
            frappe.logger().info("Entry types already present, no update needed.")

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Patch Failed: add_journal_entry_types")
        raise e
