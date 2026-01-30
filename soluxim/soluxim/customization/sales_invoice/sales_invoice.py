import frappe
from frappe.utils import flt, fmt_money,getdate
from erpnext.controllers.accounts_controller import get_due_date as get_due_date
from india_compliance.gst_india.overrides.payment_entry import get_taxes_summary
from erpnext.controllers.accounts_controller import get_discount_date,get_payment_terms
from frappe.utils import (
    add_days,
    add_months,
    cint,
    flt,
    get_last_day,
    getdate
)
from erpnext.accounts.party import (
    get_party_account_currency,

)

###############################################################################
def create_journal_entry_on_invoice_submit(self, method=None):
    if self.docstatus != 1:
        return
    if self.taxes:
        tax_amount = float(self.taxes[0].tax_amount)
        base_tax_amount = float(self.taxes[0].base_tax_amount)

        debit_account = frappe.db.get_value("Company", self.company, "custom_export_reverse_charge_account")

        if not debit_account:
            frappe.throw("Please set Export Reverse Charge Account in Company.")

        taxes = self.get("taxes")[0]

        je = frappe.get_doc({
            "doctype": "Journal Entry",
            "custom_entry_type": "Journal Entry",
            "posting_date": self.posting_date,
            "company": self.company,
            "cheque_no": self.name,
            "cheque_date": self.posting_date,
            "user_remark":f"IGST Refund Against {self.name} for {self.customer}",
            "company_gstin":frappe.db.get_value("Company",self.company,"gstin"),
            "multi_currency": 1,
            "accounts": [
                {
                    "account": self.debit_to,
                    "party_type": "Customer",
                    "party": self.customer,
                    "credit_in_account_currency": taxes.tax_amount,
                    "debit_in_account_currency": 0,
                    "account_currency": self.currency,
                    "exchange_rate": self.conversion_rate,
                    "reference_type": "Sales Invoice",
                    "reference_name": self.name,
                    "reference_due_date": self.due_date
                },
                {
                    "account": debit_account,
                    "debit_in_account_currency": taxes.base_tax_amount,
                    "credit_in_account_currency": 0,
                    "account_currency": "INR",
                    "exchange_rate": 1.0
                }
            ]
        })
        je.insert()
        je.save()
        je.submit()
        self.db_set("custom_igst_refund_jv",je.name)

        # frappe.throw(str(je.accounts[0].__dict__))

        frappe.msgprint(f"Journal Entry <b>{je.name}</b> created successfully.")

def create_journal_entry(self,method=None):
    if self.gst_category == "Overseas":
        create_journal_entry_on_invoice_submit(self)
        duty_drawback_journal_entry(self)
        roadtep_journal_entry(self)

def calculate_freight_insurance_fob_value_duty_drawback_roadtep(self,method=None):
    country = frappe.get_value("Dynamic Link",{"link_doctype":"Customer","link_name":self.customer},"parent")
    if country:
        country = frappe.get_value("Address",country,"country")
    if self.gst_category == "Overseas" and country != "India":
        self.is_export_with_gst = 1
        calculate_freight_and_insurance(self)
        calculate_duty_drawback_and_roadtep(self)


def calculate_freight_and_insurance(self,method=None):
    self.base_total_insurance = 0
    self.base_total_freight = 0

    # country = frappe.get_value("Dynamic Link",{"link_doctype":"Customer","link_name":self.customer},"parent")
    # if country:
    # 	country = frappe.get_value("Address",country,"country")

    # if self.gst_category == "Overseas" and country != "India":
    if self.custom_freight_calculated == "By Qty":
        for item in self.items:
            if self.total_freight and self.total_qty:
                item.freight = item.qty * self.total_freight/self.total_qty
                item.base_freight = item.freight * self.conversion_rate
            if self.total_insurance and self.total_qty:
                item.insurance = item.qty * self.total_insurance/self.total_qty
                item.base_insurance = item.insurance * self.conversion_rate
        self.base_total_freight = flt(self.total_freight) * flt(self.conversion_rate)
        self.base_total_insurance = flt(self.total_insurance) * flt(self.conversion_rate)

    elif self.custom_freight_calculated == "By Amount":
        for item in self.items:
            if self.total_insurance:
                item.insurance = item.amount * self.total_insurance/self.total
                item.base_insurance = item.insurance * self.conversion_rate
            if self.total_freight and self.total_qty:
                item.freight = item.amount * self.total_freight/self.total
                item.base_freight = item.freight * self.conversion_rate
        self.base_total_freight = flt(self.total_freight) * flt(self.conversion_rate)
        self.base_total_insurance = flt(self.total_insurance) * flt(self.conversion_rate)

    total_fob_value = 0
    for item in self.items:
        if self.incoterm not in ["CFR","CIF","CPT","CIP"]:
            item.fob_value = flt(item.amount)
            item.base_fob_value = flt(item.base_amount)
        else:
            item.base_fob_value = flt(item.base_amount) - flt(item.base_freight) - flt(item.base_insurance)
            item.fob_value = flt(item.amount) - flt(item.freight) - flt(item.insurance)

        total_fob_value += item.fob_value
    self.total_fob_value = total_fob_value
    self.base_total_fob_value = total_fob_value * self.conversion_rate

def calculate_duty_drawback_and_roadtep(self, method=None):
    self.total_duty_drawback = 0
    self.total_rodtep = 0

    for item in self.items:
        # Duty Drawback
        if item.custom_duty_drawback_rate and item.base_fob_value:
            item.custom_duty_drawback_amount_company_currency = (flt(item.base_fob_value) * flt(item.custom_duty_drawback_rate) / 100)
        else:
            item.custom_duty_drawback_amount_company_currency = 0
        self.total_duty_drawback += flt(item.custom_duty_drawback_amount_company_currency)

        # Roadtep
        if item.custom_rodtep_rate and item.base_fob_value:
            item.custom_rodtep_amount_company_currency = (flt(item.base_fob_value) * flt(item.custom_rodtep_rate) / 100)
        else:
            item.custom_rodtep_amount_company_currency = 0
        self.total_rodtep += flt(item.custom_rodtep_amount_company_currency)


def duty_drawback_journal_entry(self,method=None):
    if self.total_duty_drawback and self.total_duty_drawback > 0:
        # cost_center,receivable_account,income_account = frappe.db.get_values("Company",self.company,["custom_duty_drawback_cost_center","custom_duty_drawback_receivable_account","custom_duty_drawback_income_account"])
        company = frappe.db.get_all("Company", filters={"name":self.company},fields=["custom_duty_drawback_cost_center","custom_duty_drawback_receivable_account","custom_duty_drawback_income_account"])[0]

        if not company["custom_duty_drawback_income_account"]:
            frappe.throw("Select the Duty Drawback Income Account in Company")
        if not company["custom_duty_drawback_receivable_account"]:
            frappe.throw("Select the Duty Drawback Receivable Account in Company")
        if not company["custom_duty_drawback_cost_center"]:
            frappe.throw("Select the Duty Drawback Cost Center in Company")

        je = frappe.get_doc({
            "doctype":"Journal Entry",
            "custom_entry_type":"Duty Draw Back Entry",
            "posting_date":self.posting_date,
            "company":self.company,
            "cheque_no":self.name,
            "cheque_date":self.posting_date,
            "user_remark":f"Duty Draw Back Against {self.name} for {self.customer}",
            "company_gstin":frappe.db.get_value("Company",self.company,"gstin"),
            "accounts":[
                {
                    "account":company["custom_duty_drawback_income_account"],
                    "credit_in_account_currency": self.total_duty_drawback,
                    "cost_center": company["custom_duty_drawback_cost_center"]
                },
                {
                    "account": company["custom_duty_drawback_receivable_account"],
                    "debit_in_account_currency": self.total_duty_drawback,
                    "cost_center": company["custom_duty_drawback_cost_center"]
                }
            ]
        })

        je.insert()
        je.save()
        je.submit()
        self.db_set("custom_duty_drawback_jv",je.name)
        frappe.msgprint(f"Duty Draw Back Journal Entry <b>{je.name}</b> created successfully.")

def roadtep_journal_entry(self,method=None):
    if self.total_rodtep and self.total_rodtep > 0:
        # cost_center,receivable_account,income_account = frappe.db.get_values("Company",self.company,["custom_duty_drawback_cost_center","custom_duty_drawback_receivable_account","custom_duty_drawback_income_account"])
        company = frappe.db.get_all("Company", filters={"name":self.company},fields=["custom_rodtep_receivable_account","custom_rodtep_income_account","custom_rodtep_cost_center"])[0]

        if not company.get("custom_rodtep_receivable_account"):
            frappe.throw("Select the Roadtep Receivable Account in Company")
        if not company.get("custom_rodtep_income_account"):
            frappe.throw("Select the Roadtep Income Account in Company")
        if not company.get("custom_rodtep_cost_center"):
            frappe.throw("Select the Roadtep Cost center in Company")

        je = frappe.get_doc({
            "doctype":"Journal Entry",
            "custom_entry_type":"Roadtep Entry",
            "posting_date":self.posting_date,
            "company":self.company,
            "cheque_no":self.name,
            "cheque_date":self.posting_date,
            "user_remark":f"Roadtep Against {self.name} for {self.customer}",
            "company_gstin":frappe.db.get_value("Company",self.company,"gstin"),
            "accounts":[
                {
                    "account":company.get("custom_rodtep_income_account"),
                    "credit_in_account_currency": self.total_rodtep,
                    "cost_center": company.get("custom_rodtep_cost_center")
                },
                {
                    "account": company.get("custom_rodtep_receivable_account"),
                    "debit_in_account_currency": self.total_rodtep,
                    "cost_center": company.get("custom_rodtep_cost_center")
                }
            ]
        })
        je.insert(ignore_mandatory=True)
        je.save()
        je.submit()
        self.db_set("custom_rodtep_jv",je.name)
        frappe.msgprint(f"Roadtep Journal Entry <b>{je.name}</b> created successfully.")

def calculate_grossweight_tareweight_packages(self,method=None):
    self.custom_total_gross_weight = 0
    self.custom_total_tare_weight = 0
    self.custom_total_packages = 0

    for item in self.items:
        item.custom_gross_wt = flt(item.qty)+flt(item.custom_tare_weight)
        self.custom_total_gross_weight += flt(item.custom_gross_wt)
        self.custom_total_tare_weight += flt(item.custom_tare_weight)
        self.custom_total_packages += flt(item.custom_no_of_packages)


def cancel_linked_jvs(doc, method):
    if doc.custom_duty_drawback_jv:
        try:
            dd_jv = frappe.get_doc("Journal Entry", doc.custom_duty_drawback_jv)
            if dd_jv.docstatus == 1:
                dd_jv.cancel()
                frappe.msgprint(f"Duty Drawback JV {dd_jv.name} cancelled.")
        except Exception as e:
            frappe.throw(f"Error cancelling Duty Drawback JV: {e}")

    if doc.custom_rodtep_jv:
        try:
            rodtep_jv = frappe.get_doc("Journal Entry", doc.custom_rodtep_jv)
            if rodtep_jv.docstatus == 1:
                rodtep_jv.cancel()
                frappe.msgprint(f"RODTEP JV {rodtep_jv.name} cancelled.")
        except Exception as e:
            frappe.throw(f"Error cancelling RODTEP JV: {e}")


def set_income_account_based_on_gst_category(self, method=None):
    if not self.customer or not self.items:
        return
    
    company = frappe.db.get_value("Company", self.company, ["custom_default_export_income_account", "default_income_account"], as_dict=1)

    if frappe.db.get_value("Customer", self.customer, "gst_category") == "Overseas":
        income_account_to_use = company.get("custom_default_export_income_account")
    else:
        income_account_to_use = company.get("default_income_account")

    for item in self.items:
        item.income_account = income_account_to_use
