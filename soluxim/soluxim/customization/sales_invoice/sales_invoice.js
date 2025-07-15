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
		calculate_freight_and_insurance(frm);
	},
	// total_qty: function(frm) {
	// 	console.log("Validate called",frm.doc.total_qty);
	// 	calculate_rodtep_and_duty_drawback(frm);
	// 	calculate_freight_and_insurance(frm);
	// 	console.log("Validate called",frm.doc.total_qty);

	// },
	refresh: function (frm) {
		console.log("Validate called",frm.doc.total_qty);
		update_currency_labels(frm);
		// calculate_rodtep_and_duty_drawback(frm);
		
	},
	currency: function (frm) {
		update_currency_labels(frm);
	},
	total_freight: function (frm) {
		console.log("Total Freight changed", frm.doc.total_freight);
		calculate_freight_and_insurance(frm);
		calculate_rodtep_and_duty_drawback(frm);
	},

	total_insurance: function (frm) {
		calculate_freight_and_insurance(frm);
		calculate_rodtep_and_duty_drawback(frm);
	},
	incoterm: function (frm) {
		calculate_freight_and_insurance(frm);
	},
	total_qty: function (frm) {
		console.log("Total Qty changed", frm.doc.total_qty);
		calculate_freight_and_insurance(frm);
		calculate_rodtep_and_duty_drawback(frm);
	}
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
    custom_tare_weight: function(frm,cdt,cdn){
		calculate_gross_weights(frm, cdt, cdn);
	},
    custom_gross_wt: function(frm,cdt,cdn){
		calculate_tare_weights(frm, cdt, cdn);
	},
	custom_packing_size: function(frm,cdt,cdn){
		calculate_packing_size_from_packages(frm, cdt, cdn);
	},
    custom_no_of_packages: function(frm,cdt,cdn){
		calculate_packages_from_packing_size(frm, cdt, cdn);
	}
});
function calculate_tare_weights(frm, cdt, cdn){
    let row = locals[cdt][cdn];
    if (row.qty && row.custom_gross_wt){
		// frappe.model.set_value(cdt, cdn, "custom_gross_wt", row.qty);
        frappe.model.set_value(cdt, cdn, "custom_tare_weight",  row.custom_gross_wt - row.qty);
    }
    else {
        frappe.model.set_value(cdt, cdn, "custom_gross_wt", row.qty);
    }
}
function calculate_gross_weights(frm, cdt, cdn){
    let row = locals[cdt][cdn];
    if (row.qty && row.custom_tare_weight){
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
	qty: function(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		console.log("Item code changed", row.item_code);
		calculate_freight_and_insurance(frm, cdt, cdn);
		calculate_rodtep_and_duty_drawback(frm, cdt, cdn);
	},
	custom_rodtep_rate: function(frm, cdt, cdn) {
		calculate_rodtep_and_duty_drawback(frm, cdt, cdn);
	},
	custom_duty_drawback_rate: function(frm, cdt, cdn) {
		calculate_rodtep_and_duty_drawback(frm, cdt, cdn);
	}
});


// function calculate_rodtep_and_duty_drawback(frm) {
//     if (frm.doc.gst_category !== "Overseas") return;

// 	frappe.db.get_value("Address", frm.doc.customer_address, "country").then(r => {
// 		if (r && r.message && r.message.country && r.message.country !== "India") {
// 			let total_rodtep = 0;
// 			let total_duty_drawback = 0;

// 			(frm.doc.items || []).forEach((item) => {
// 				let base_fob = flt(item.base_fob_value || 0);

// 				if (item.custom_rodtep_rate && base_fob) {
// 					item.custom_rodtep_amount_company_currency =
// 						(flt(base_fob) * flt(item.custom_rodtep_rate)) / 100;
// 				} else {
// 					item.custom_rodtep_amount_company_currency = 0;
// 				}
// 				total_rodtep += flt(item.custom_rodtep_amount_company_currency);

// 				if (item.custom_duty_drawback_rate && base_fob) {
// 					item.custom_duty_drawback_amount_company_currency =
// 						(flt(base_fob) * flt(item.custom_duty_drawback_rate)) / 100;
// 				} else {
// 					item.custom_duty_drawback_amount_company_currency = 0;
// 				}
// 				total_duty_drawback += flt(item.custom_duty_drawback_amount_company_currency);
// 			});

// 			frm.set_value("total_rodtep", total_rodtep);
// 			frm.set_value("total_duty_drawback", total_duty_drawback);
// 			frm.refresh_fields("items");
// 		}
// 	});
// }
function calculate_rodtep_and_duty_drawback(frm) {
	if (frm.doc.gst_category !== "Overseas") return;

	frappe.db.get_value("Address", frm.doc.customer_address, "country").then(r => {
		if (r && r.message && r.message.country && r.message.country !== "India") {
			let total_rodtep = 0;
			let total_duty_drawback = 0;

			(frm.doc.items || []).forEach((item) => {
				const cdt = item.doctype;
				const cdn = item.name;

				// let base_fob = flt(item.base_fob_value || 0);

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
			});

			frm.set_value("total_rodtep", total_rodtep);
			frm.set_value("total_duty_drawback", total_duty_drawback);
		}
	});
}


// function calculate_freight_and_insurance(frm) {
//     if (frm.doc.gst_category !== "Overseas") return;

//     frappe.db.get_value("Address", frm.doc.customer_address, "country").then(r => {
//         if (!r.message || r.message.country === "India") return;
//         let total_fob_value = 0;

//         (frm.doc.items || []).forEach(item => {
//             if (frm.doc.custom_freight_calculated === "By Qty" && flt(frm.doc.total_qty) > 0) {
//                 item.freight = flt(item.qty) * flt(frm.doc.total_freight || 0) / flt(frm.doc.total_qty || 0);
// 				console.log("qty",item.qty)
// 				console.log("total frieght",frm.doc.total_freight)
// 				console.log("total qty",frm.doc.total_qty)
// 				console.log("frieght",item.freight)
// 				// frappe.model.set_value(cdt, cdn, "freight", flt(item.qty || 0) * flt(frm.doc.total_freight || 0) / flt(frm.doc.total_qty || 0));
//                 item.base_freight = item.freight * flt(frm.doc.conversion_rate);

//                 item.insurance = flt(item.qty || 0) * flt(frm.doc.total_insurance || 0) / flt(frm.doc.total_qty || 0);
//                 item.base_insurance = item.insurance * flt(frm.doc.conversion_rate || 1);
//             }

//             if (frm.doc.custom_freight_calculated === "By Amount" && flt(frm.doc.total) > 0) {
//                 item.freight = flt(item.amount || 0) * flt(frm.doc.total_freight || 0) / flt(frm.doc.total || 0);
//                 item.base_freight = item.freight * flt(frm.doc.conversion_rate);

//                 item.insurance = flt(item.amount || 0) * flt(frm.doc.total_insurance || 0) / flt(frm.doc.total || 0);
//                 item.base_insurance = item.insurance * flt(frm.doc.conversion_rate);
//             }

//             if (["CFR", "CIF", "CPT", "CIP"].includes(frm.doc.incoterm)) {
//                 item.fob_value =  flt(item.amount) - flt(item.freight) - flt(item.insurance);
//                 item.base_fob_value = flt(item.base_amount) - flt(item.base_freight) - flt(item.base_insurance);
//             } else {
//                 item.fob_value =  flt(item.amount || 0);
//                 item.base_fob_value = flt(item.base_amount || 0);
//             }

//             total_fob_value += flt(item.fob_value);
//         });

//         frm.set_value("base_total_freight", flt(frm.doc.total_freight) * flt(frm.doc.conversion_rate));
//         frm.set_value("base_total_insurance", flt(frm.doc.total_insurance) * flt(frm.doc.conversion_rate));
//         frm.set_value("total_fob_value", total_fob_value);
//         frm.set_value("base_total_fob_value", total_fob_value * flt(frm.doc.conversion_rate));

//         frm.refresh_field("items");
//     });
// }

function calculate_freight_and_insurance(frm) {
    if (frm.doc.gst_category !== "Overseas") return;

    frappe.db.get_value("Address", frm.doc.customer_address, "country").then(r => {
        if (!r.message || r.message.country === "India") return;
        let total_fob_value = 0;

        (frm.doc.items || []).forEach(item => {
            const cdt = item.doctype;
            const cdn = item.name;

            if (frm.doc.custom_freight_calculated === "By Qty" && flt(frm.doc.total_qty) > 0) {

                frappe.model.set_value(cdt, cdn, "freight", flt(item.qty) * flt(frm.doc.total_freight || 0) / flt(frm.doc.total_qty || 0));
                frappe.model.set_value(cdt, cdn, "insurance", flt(item.qty || 0) * flt(frm.doc.total_insurance || 0) / flt(frm.doc.total_qty || 0));
                frappe.model.set_value(cdt, cdn, "base_freight", item.freight * flt(frm.doc.conversion_rate));
                frappe.model.set_value(cdt, cdn, "base_insurance", item.insurance * flt(frm.doc.conversion_rate));
            }

            if (frm.doc.custom_freight_calculated === "By Amount" && flt(frm.doc.total) > 0) {
                const freight = flt(item.amount || 0) * flt(frm.doc.total_freight || 0) / flt(frm.doc.total || 0);
                const insurance = flt(item.amount || 0) * flt(frm.doc.total_insurance || 0) / flt(frm.doc.total || 0);
                const base_freight = freight * flt(frm.doc.conversion_rate);
                const base_insurance = insurance * flt(frm.doc.conversion_rate);

                frappe.model.set_value(cdt, cdn, "freight", freight);
                frappe.model.set_value(cdt, cdn, "insurance", insurance);
                frappe.model.set_value(cdt, cdn, "base_freight", base_freight);
                frappe.model.set_value(cdt, cdn, "base_insurance", base_insurance);
            }
            let fob_value = 0;
            let base_fob_value = 0;

            if (["CFR", "CIF", "CPT", "CIP"].includes(frm.doc.incoterm)) {
                fob_value = flt(item.amount || 0) - flt(item.freight || 0) - flt(item.insurance || 0);
                base_fob_value = flt(item.base_amount || 0) - flt(item.base_freight || 0) - flt(item.base_insurance || 0);
            } else {
                fob_value = flt(item.amount || 0);
                base_fob_value = flt(item.base_amount || 0);
            }

            frappe.model.set_value(cdt, cdn, "fob_value", fob_value);
            frappe.model.set_value(cdt, cdn, "base_fob_value", base_fob_value);

            total_fob_value += flt(fob_value);
        });

        frm.set_value("base_total_freight", flt(frm.doc.total_freight) * flt(frm.doc.conversion_rate));
        frm.set_value("base_total_insurance", flt(frm.doc.total_insurance) * flt(frm.doc.conversion_rate));
        frm.set_value("total_fob_value", total_fob_value);
        frm.set_value("base_total_fob_value", total_fob_value * flt(frm.doc.conversion_rate));
    });
}
