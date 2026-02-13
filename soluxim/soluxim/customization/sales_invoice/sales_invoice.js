frappe.ui.form.on("Sales Invoice", {
	setup: function (frm) {
		update_currency_labels(frm);
	},
	before_save: function (frm) {
		calculate_exim_totals(frm);
		calculate_fob_rodtep_and_drawback_amount(frm);	
	},
	refresh: function (frm) {
		update_currency_labels(frm);
	},
	currency: function (frm) {
		update_currency_labels(frm);
	},
	incoterm: function (frm) {
		calculate_fob_rodtep_and_drawback_amount(frm);
	},

});

function update_currency_labels(frm) {
	if (!frm.doc.currency || !frm.doc.company) return;

	const invoice_currency = frm.doc.currency;
	
	frm.fields_dict.items.grid.update_docfield_property(
		"custom_rate_with_freight",
		"label",
		`Rate With Freight (${invoice_currency})`
	);
	frm.fields_dict.items.grid.update_docfield_property(
		"custom_amount_with_freight",
		"label",
		`Amount WithFreight (${invoice_currency})`
	);
	frm.fields_dict.items.grid.update_docfield_property(
		"fob_value",
		"label",
		`FOB Value (${invoice_currency})`
	);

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

	qty: function(frm, cdt, cdn) {
		calculate_fob_rodtep_and_drawback_amount(frm);
	},
	custom_rodtep_rate: function(frm, cdt, cdn) {
		calculate_fob_rodtep_and_drawback_amount(frm);
	},
	custom_duty_drawback_rate: function(frm, cdt, cdn) {
		calculate_fob_rodtep_and_drawback_amount(frm);
	},
	amount: function(frm, cdt, cdn) {
        calculate_fob_rodtep_and_drawback_amount(frm);
    },
    rate: function(frm, cdt, cdn) {
        calculate_fob_rodtep_and_drawback_amount(frm);
    },
    item_code: function(frm, cdt, cdn) {
        calculate_fob_rodtep_and_drawback_amount(frm);
    },
	base_fob_value: function(frm, cdt, cdn) {
		calculate_fob_rodtep_and_drawback_amount(frm);
	}
});

function calculate_exim_totals(frm) {
	let total_tare = 0;
	let total_gross = 0;
	let total_packages = 0;

	(frm.doc.items || []).forEach(row => {
		total_tare += flt(row.custom_tare_weight || 0);
		total_gross += flt(row.custom_gross_wt || 0);
		total_packages += flt(row.custom_no_of_packages || 0);
	});

	frm.set_value("custom_total_tare_weight", total_tare);
	frm.set_value("custom_total_gross_weight", total_gross);
	frm.set_value("custom_total_packages", total_packages);
}

function calculate_fob_rodtep_and_drawback_amount(frm) {
	if (frm.doc.gst_category !== "Overseas") return;

	frappe.db.get_value("Address", frm.doc.customer_address, "country").then(r => {
		if (!r.message || r.message.country === "India") return;
		let total_fob_value = 0;
		let total_rodtep=0;
		let total_duty_drawback=0;

		frm.doc.items.forEach((item) => {
			const cdt = item.doctype;
			const cdn = item.name;

			let fob_value = 0;
			let base_fob_value = 0;
			
			fob_value = flt(item.amount || 0);
			base_fob_value = flt(item.base_amount);


			frappe.model.set_value(cdt, cdn, "fob_value", fob_value);
			frappe.model.set_value(cdt, cdn, "base_fob_value", base_fob_value);
			frm.refresh_field("base_fob_value");

			total_fob_value += flt(fob_value);
			
			let rodtep_amt = 0;
			if (item.custom_rodtep_rate && item.base_fob_value) {
				rodtep_amt = (flt(item.base_fob_value) * flt(item.custom_rodtep_rate)) / 100;
			}
			total_rodtep += rodtep_amt;
			frappe.model.set_value(cdt, cdn, "custom_rodtep_amount_company_currency", rodtep_amt);

			let drawback_amt = 0;
			if (item.custom_duty_drawback_rate && item.base_fob_value) {
				drawback_amt = (flt(item.base_fob_value) * flt(item.custom_duty_drawback_rate)) / 100;
			}
			total_duty_drawback += drawback_amt;
			frappe.model.set_value(cdt, cdn, "custom_duty_drawback_amount_company_currency", drawback_amt);
			frm.set_value("total_rodtep", total_rodtep);
			frm.set_value("total_duty_drawback", total_duty_drawback);

		});
		
		frm.set_value("total_fob_value", total_fob_value);
		frm.set_value("base_total_fob_value", total_fob_value * flt(frm.doc.conversion_rate));
		frm.refresh_field("custom_duty_drawback_amount_company_currency");
	});
}
frappe.ui.form.on("Sales Invoice Item", {
    item_code(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        if (!frm.doc.customer || !frm.doc.company) return;
        setTimeout(() => {
            frappe.db.get_value("Customer", frm.doc.customer, "gst_category")
                .then(cust => {
                    return frappe.db.get_value("Company", frm.doc.company,
                        ["default_income_account", "custom_default_export_income_account"])
                        .then(comp => {

                            let income_account_to_use = comp.message.default_income_account;

                            if (cust.message.gst_category === "Overseas") {
                                income_account_to_use = comp.message.custom_default_export_income_account;
                            }
                            frappe.model.set_value(cdt, cdn, "income_account", income_account_to_use);
                            
                            frm.refresh_field("items");
                        });
                });
        }, 500);
    }
})
frappe.ui.form.on("Sales Invoice", {
    customer(frm) {
        if (!frm.doc.customer || !frm.doc.company) return;

        frappe.db.get_value("Customer",frm.doc.customer,"gst_category",
            (cust) => {
                frappe.db.get_value("Company",frm.doc.company,["default_income_account","custom_default_export_income_account"],
                    (comp) => {
                        let income_account_to_use = comp.default_income_account;
                        if (cust.gst_category === "Overseas") {
                            income_account_to_use =comp.custom_default_export_income_account;}
                        (frm.doc.items || []).forEach(item => {
                            item.income_account = income_account_to_use;
                        });
                        frm.refresh_field("items");
                    }
                );
            }
        );
    },
    validate(frm) {
        calculate_rate_and_amount(frm);
    }
});

function calculate_rate_and_amount(frm) {
    let total_shipping_tax = 0;
    let total_qty = flt(frm.doc.total_qty);

    if (!total_qty) 
		return;
    (frm.doc.taxes).forEach(tax => {
        if (tax.custom_is_shipping_income_account == 1) 
	{total_shipping_tax += flt(tax.tax_amount);}
    });
    let shipping_per_qty = parseFloat((total_shipping_tax / total_qty).toFixed(4));
    (frm.doc.items).forEach(item => {
        let rate = flt(item.rate);
        let qty = flt(item.qty);
        let rate_with_freight = parseFloat((rate + shipping_per_qty).toFixed(4));
        let amount_with_freight = parseFloat((rate_with_freight * qty).toFixed(4));

        frappe.model.set_value(item.doctype,item.name,"custom_rate_with_freight",rate_with_freight);
        frappe.model.set_value(item.doctype,item.name,"custom_amount_with_freight",amount_with_freight);
    });
}
