// frappe.ui.form.on('Sales Invoice', {
//     onload: function(frm) {
//         if (frm.doc.customer) {
//             frappe.db.get_value("Customer", frm.doc.customer, "gst_category")
//                 .then(r => {
//                     let gst_category = r.message.gst_category;
//                     frm.set_df_property("exim_section", "hidden", gst_category !== "Overseas");
//                 });
//         }
//     }
// });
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
