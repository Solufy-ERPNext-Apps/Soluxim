frappe.ui.form.on('Sales Invoice', {
	custom_freight_calculated: function(frm) {
		if (frm.doc.custom_freight_calculated == "By Amount" && frm.doc.custom_freight_amount == "By Qty") {
			frm.set_df_property("total_freight", "read_only", 1);
			frm.set_df_property("total_insurance", "read_only", 1);
			
		} else {
			frm.set_df_property("total_freight", "read_only", 0);
			frm.set_df_property("total_insurance", "read_only", 0);
			
		}
	}	
});
frappe.ui.form.on('Sales Invoice Item', {
	on_change: function(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		// if(!row.custom_tare_weight && !row.custom_gross_wt && row.qty) {
		// 	row.custom_tare_weight = 0;
		// 	row.custom_gross_wt = row.qty;
		// }
		// else if(!row.custom_tare_weight && row.custom_gross_wt && !row.qty) {
		// 	row.custom_tare_weight = row.custom_gross_wt;
		// 	row.qty = 0;
		// }
		// else if(row.custom_tare_weight && !row.custom_gross_wt && !row.qty) {
		// 	row.custom_gross_wt = row.custom_tare_weight;
		// 	row.qty = 0;
		// }
		if(row.custom_tare_weight && row.custom_gross_wt && !row.qty) {
			row.qty = row.custom_gross_wt - row.custom_tare_weight;
		}
		else if(row.custom_tare_weight && !row.custom_gross_wt && row.qty) {
			row.custom_gross_wt = row.qty + row.custom_tare_weight;
		}
		else if(!row.custom_tare_weight && row.custom_gross_wt && row.qty) {
			row.custom_tare_weight = row.custom_gross_wt - row.qty;
		}
		frm.refresh_field('items');
	}
});

