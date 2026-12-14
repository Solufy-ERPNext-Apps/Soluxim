# Soluxim

Soluxim is a Frappe app by Solufy for Indian exporters on ERPNext. It adds export shipment details, FOB value, Duty Drawback and RoDTEP incentives, IGST refund accounting and export print formats to the standard selling flow.

It works on top of ERPNext and India Compliance. An overseas Sales Invoice calculates its export values on save and books the related Journal Entries on submit, so your export receivables stay in the books without manual entries.

## Features

- Capture shipment details on Sales Order, Delivery Note and Sales Invoice: port of loading and discharge, final destination, country of destination and origin, mode of shipment, vessel or flight number, delivery terms, and marks and numbers.
- Record container size, FCL or LCL movement, BL number and date, AWB number and date, marine policy and insurance company on the Sales Invoice.
- Calculate FOB value per item and per invoice, in invoice currency and company currency.
- Calculate Duty Drawback and RoDTEP from item-wise rates on the FOB value.
- Book the IGST refund, Duty Drawback and RoDTEP Journal Entries when an overseas Sales Invoice is submitted, and cancel them when the invoice is cancelled.
- Add `Duty Drawback Entry` and `RoDTEP Entry` voucher types to Journal Entry.
- Post overseas invoices to a separate default export income account.
- Calculate payment-term due dates from the Bill of Lading date.
- Calculate tare weight, gross weight and number of packages per item and per invoice.
- Spread freight charges over the invoiced quantity to show rate and amount with freight.
- Store LUT details (LUT number, date and validity) and link them to export invoices.
- Print notify party details and REX declaration on export documents.
- Store buyer registration numbers on Customer: VAT, EORI, USCI, TIN, CR, ECTN, DONS and company number.
- Ship 11 export print formats, with bank details taken from the company's default Bank Account.

## Print Formats

| Print Format | DocType |
| --- | --- |
| Pro-Forma Invoice Export | Sales Order |
| Export Invoice | Sales Invoice |
| Commercial Invoice | Sales Invoice |
| Custom Invoice | Sales Invoice |
| Packing List Sales Invoice | Sales Invoice |
| Commercial Packing List | Sales Invoice |
| Custom Packing List | Sales Invoice |
| Export Value Declaration | Sales Invoice |
| FORM SDF | Sales Invoice |
| Shipper's Letter of Instruction | Sales Invoice |
| Shipper Certification | Sales Invoice |

## Requirements

- Frappe / ERPNext v16 bench
- India Compliance v16
- Python 3.14+

## Installation

Run the following from your bench directory:

```bash
bench get-app erpnext
bench get-app india_compliance
bench get-app https://github.com/Solufy-ERPNext-Apps/Soluxim
bench --site <your-site> install-app soluxim
bench --site <your-site> migrate && bench restart
```

Soluxim creates its custom fields, property setters and Journal Entry voucher types on every `bench migrate`.

## Setup

1. Open **Company** and go to the Soluxim account fields.
2. Set the export accounts:
   - `Default Export Income Account`
   - `Export Reverse Charge Account`
   - `Duty Drawback Receivable Account`, `Duty Drawback Income Account` and `Duty Drawback Cost Center`
   - `Rodtep Receivable Account`, `Rodtep Income Account` and `Rodtep Cost Center`
3. Create a **Bank Account** for the company. Enable `Is Company Account` and `Is Default`, and set the IFSC in `Branch Code`. Set the SWIFT number on the **Bank** and link an **Address** to the Bank Account. The print formats use these details.
4. On the **Account** used for freight income, enable `Is Freight Income Account`.
5. Create **Port Details** for your ports of loading and discharge.
6. Create **LUT Details** for your current Letter of Undertaking.
7. Optionally create **Packaging Material** records for item packing.

## Export Invoice Workflow

1. Create a Sales Invoice for a customer with GST category `Overseas` and an address outside India.
2. Fill in the shipment details, LUT detail and notify party.
3. On each item, set the Duty Drawback rate, RoDTEP rate, packages and tare weight per package.
4. Save the invoice. Soluxim calculates FOB values, Duty Drawback, RoDTEP, weights, packages and rate with freight.
5. Submit the invoice. Soluxim creates and submits:
   - an IGST refund Journal Entry, when IGST is charged,
   - a `Duty Drawback Entry`, when the total Duty Drawback is more than zero,
   - a `RoDTEP Entry`, when the total RoDTEP is more than zero.
6. Open the linked Journal Entries from `IGST Refund Jv`, `Duty Drawback JV` and `Rodtep JV` on the invoice.
7. Print the export documents from the print formats above.

## Behavior Notes

- Only invoices with GST category `Overseas` create Journal Entries.
- FOB value is zero when the customer address is in India.
- Submitting an overseas invoice stops with a message when a required Company account is not set.
- Cancelling the Sales Invoice cancels its submitted Journal Entries.
- When `BL Date` is set, payment-term due dates start from it, but not before the posting date.
- When an invoice changes from `Overseas` to another GST category, its items move back to the default income account.

## Project Structure

- [hooks.py](soluxim/hooks.py) registers the Sales Invoice events, the class extension, the form script and the print format Jinja method.
- [migrate.py](soluxim/migrate.py) creates the custom fields, property setters and Journal Entry voucher types after migrate.
- [sales_invoice.py](soluxim/soluxim/customization/sales_invoice/sales_invoice.py) calculates FOB, incentives, weights, freight and the export income account.
- [journal_entries.py](soluxim/soluxim/customization/sales_invoice/journal_entries.py) books and cancels the IGST refund, Duty Drawback and RoDTEP entries.
- [payment_terms.py](soluxim/soluxim/customization/sales_invoice/payment_terms.py) calculates due dates from the BL date.
- [print_format.py](soluxim/soluxim/customization/print_format.py) gives the print formats the company's default bank account.
- [custom_fields](soluxim/soluxim/custom_fields) and [property_setter](soluxim/soluxim/property_setter) hold the field definitions per DocType.

## Verification Checklist

- `bench migrate` completes and the Soluxim fields show on Company, Customer and Sales Invoice.
- An overseas Sales Invoice shows FOB, Duty Drawback and RoDTEP totals after save.
- Submitting the invoice creates the linked IGST refund, Duty Drawback and RoDTEP Journal Entries.
- Cancelling the invoice cancels those Journal Entries.
- The Export Invoice print format shows the company's default bank details.

## Support

Maintained by Solufy.

- Company: Solufy Pvt. Ltd.
- Email: sahil@solufy.in

## License

MIT
