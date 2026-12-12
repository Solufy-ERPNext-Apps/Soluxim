// Payment terms run from the BL date when one is set; the server applies the same rule on save.
erpnext.accounts.SalesInvoiceController = class SoluximSalesInvoiceController extends (
	erpnext.accounts.SalesInvoiceController
) {
	payment_terms_template() {
		const doc = this.frm.doc;
		if (!doc.payment_terms_template || doc.is_return) return;

		frappe.call({
			method: "erpnext.controllers.accounts_controller.get_payment_terms",
			args: {
				terms_template: doc.payment_terms_template,
				posting_date: doc.posting_date,
				grand_total: doc.rounded_total || doc.grand_total,
				base_grand_total: doc.base_rounded_total || doc.base_grand_total,
				bill_date: doc.custom_bl_date,
			},
			callback: (r) => {
				if (!r.message || r.exc) return;
				this.frm.set_value("payment_schedule", r.message);
				this.update_payment_schedule_grid_labels(this.get_company_currency());
			},
		});
	}

	custom_bl_date() {
		this.recalculate_terms();
	}
};

extend_cscript(cur_frm.cscript, new erpnext.accounts.SalesInvoiceController({ frm: cur_frm }));

frappe.ui.form.on("Sales Invoice", {
	setup: update_currency_labels,
	refresh: update_currency_labels,
	currency: update_currency_labels,
	company: update_currency_labels,
});

function update_currency_labels(frm) {
	if (!frm.doc.currency || !frm.doc.company) return;

	const invoice_currency = frm.doc.currency;
	const company_currency = erpnext.get_currency(frm.doc.company);
	const item_labels = {
		custom_rate_with_freight: __("Rate With Freight ({0})", [invoice_currency]),
		custom_amount_with_freight: __("Amount With Freight ({0})", [invoice_currency]),
		fob_value: __("FOB Value ({0})", [invoice_currency]),
		base_fob_value: __("FOB Value ({0})", [company_currency]),
		custom_rodtep_amount_company_currency: __("RoDTEP Amount ({0})", [company_currency]),
		custom_duty_drawback_amount_company_currency: __("Duty Drawback Amount ({0})", [
			company_currency,
		]),
	};
	const invoice_labels = {
		total_fob_value: __("Total FOB Value ({0})", [invoice_currency]),
		base_total_fob_value: __("Total FOB Value ({0})", [company_currency]),
		total_rodtep: __("Total RoDTEP ({0})", [company_currency]),
		total_duty_drawback: __("Total Duty Drawback ({0})", [company_currency]),
	};

	for (const [fieldname, label] of Object.entries(item_labels)) {
		frm.fields_dict.items.grid.update_docfield_property(fieldname, "label", label);
	}
	for (const [fieldname, label] of Object.entries(invoice_labels)) {
		frm.set_df_property(fieldname, "label", label);
	}
}
