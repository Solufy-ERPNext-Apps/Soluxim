frappe.ui.form.on("Sales Invoice", {
	custom_freight_calculated: function (frm) {
		if (
			frm.doc.custom_freight_calculated === "By Amount" &&
			frm.doc.custom_freight_amount === "By Qty"
		) {
			frm.set_df_property("total_freight", "read_only", 1);
			frm.set_df_property("total_insurance", "read_only", 1);
		} else {
			frm.set_df_property("total_freight", "read_only", 0);
			frm.set_df_property("total_insurance", "read_only", 0);
		}
	},

	refresh: function (frm) {
		update_currency_labels(frm);
		calculate_rodtep_and_duty_drawback(frm);
	},

	currency: function (frm) {
		update_currency_labels(frm);
	},
});

function update_currency_labels(frm) {
	if (!frm.doc.currency || !frm.doc.company) return;

	const invoice_currency = frm.doc.currency;

	frm.fields_dict.items.grid.update_docfield_property(
		"insurance",
		"label",
		`Insurance (${invoice_currency})`
	);
	frm.fields_dict.items.grid.update_docfield_property(
		"freight",
		"label",
		`Freight (${invoice_currency})`
	);
	frm.fields_dict.items.grid.update_docfield_property(
		"fob_value",
		"label",
		`FOB Value (${invoice_currency})`
	);

	frm.set_df_property("total_insurance", "label", `Total Insurance (${invoice_currency})`);
	frm.set_df_property("total_freight", "label", `Total Freight (${invoice_currency})`);
	frm.set_df_property("total_fob_value", "label", `Total FOB Value (${invoice_currency})`);

	frappe.call({
		method: "frappe.client.get_value",
		args: {
			doctype: "Company",
			filters: { name: frm.doc.company },
			fieldname: "default_currency",
		},
		callback: function (r) {
			if (r.message) {
				const company_currency = r.message.default_currency;

				frm.fields_dict.items.grid.update_docfield_property(
					"base_insurance",
					"label",
					`Insurance (${company_currency})`
				);
				frm.fields_dict.items.grid.update_docfield_property(
					"custom_rodtep_amount_company_currency",
					"label",
					`Rodtep Amount (${company_currency})`
				);
				frm.fields_dict.items.grid.update_docfield_property(
					"base_fob_value",
					"label",
					`FOB Value (${company_currency})`
				);
				frm.fields_dict.items.grid.update_docfield_property(
					"custom_duty_drawback_amount_company_currency",
					"label",
					`Duty Drawback Amount (${company_currency})`
				);
				frm.fields_dict.items.grid.update_docfield_property(
					"base_freight",
					"label",
					`Freight (${company_currency})`
				);

				frm.set_df_property(
					"base_total_insurance",
					"label",
					`Total Insurance (${company_currency})`
				);
				frm.set_df_property(
					"base_total_freight",
					"label",
					`Total Freight (${company_currency})`
				);
				frm.set_df_property(
					"base_total_fob_value",
					"label",
					`Total FOB Value (${company_currency})`
				);
				frm.set_df_property("total_rodtep", "label", `Total Rodtep (${company_currency})`);
				frm.set_df_property(
					"total_duty_drawback",
					"label",
					`Total Duty Drawback (${company_currency})`
				);
			}
		},
	});
}
frappe.ui.form.on('Sales Invoice Item', {
    custom_tare_weight: calculate_gross_weights,
    custom_gross_wt: calculate_tare_weights,
    custom_packing_size: calculate_packing_size_from_packages,
    custom_no_of_packages: calculate_packages_from_packing_size,
	// custom_duty_drawback_rate: calculate_custom_duty_drawback_rate
});
function calculate_tare_weights(frm, cdt, cdn){
    let row = locals[cdt][cdn];
    if (row.qty && row.custom_gross_wt){
        frappe.model.set_value(cdt, cdn, "custom_tare_weight",  row.custom_gross_wt - row.qty);
    }
    else {
        frappe.model.set_value(cdt, cdn, "custom_gross_wt", row.qty);
    }
}
function calculate_gross_weights(frm, cdt, cdn){
    let row = locals[cdt][cdn];
    if (row.qty && row.custom_gross_wt){
        frappe.model.set_value(cdt, cdn, "custom_gross_wt",  row.qty + row.custom_tare_weight);
    }
    else {
        frappe.model.set_value(cdt, cdn, "custom_tare_weight", 0);
    }
}

function calculate_packages_from_packing_size(frm, cdt, cdn) {
    let row = locals[cdt][cdn];
    if (row.custom_no_of_packages && row.qty) {
        let no_of_packing = row.qty / row.custom_no_of_packages;
        frappe.model.set_value(cdt, cdn, "custom_packing_size", no_of_packing);
    } else{
        frappe.model.set_value(cdt, cdn, "custom_packing_size", 0);
    }
}
function calculate_packing_size_from_packages(frm, cdt, cdn) {
    let row = locals[cdt][cdn];
    if (row.custom_packing_size && row.qty) {
        let no_of_packages = row.qty / row.custom_packing_size;
        frappe.model.set_value(cdt, cdn, "custom_no_of_packages", no_of_packages);
    } else {
        frappe.model.set_value(cdt, cdn, "custom_no_of_packages", 0);
    }
}

frappe.ui.form.on("Sales Invoice Item", {
	refresh(frm) {
		calculate_rodtep_and_duty_drawback(frm);
	},
	custom_rodtep_rate(frm) {
		calculate_rodtep_and_duty_drawback(frm);
	},
	custom_duty_drawback_rate(frm) {
		calculate_rodtep_and_duty_drawback(frm);
	},
	base_fob_value(frm) {
		calculate_rodtep_and_duty_drawback(frm);
	}
});

function calculate_rodtep_and_duty_drawback(frm) {
	frappe.db.get_value("Address", frm.doc.customer_address, "country").then(r => {
		if (r && r.message && r.message.country && r.message.country !== "India") {
			let total_rodtep = 0;
			let total_duty_drawback = 0;

			(frm.doc.items || []).forEach((item) => {
				let base_fob = flt(item.base_fob_value || 0);

				if (item.custom_rodtep_rate && base_fob) {
					item.custom_rodtep_amount_company_currency =
						(flt(base_fob) * flt(item.custom_rodtep_rate)) / 100;
				} else {
					item.custom_rodtep_amount_company_currency = 0;
				}
				total_rodtep += flt(item.custom_rodtep_amount_company_currency);

				if (item.custom_duty_drawback_rate && base_fob) {
					item.custom_duty_drawback_amount_company_currency =
						(flt(base_fob) * flt(item.custom_duty_drawback_rate)) / 100;
				} else {
					item.custom_duty_drawback_amount_company_currency = 0;
				}
				total_duty_drawback += flt(item.custom_duty_drawback_amount_company_currency);
			});

			frm.set_value("total_rodtep", total_rodtep);
			frm.set_value("total_duty_drawback", total_duty_drawback);
			frm.refresh_fields();
		}
	});
}
