import streamlit as st
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from io import BytesIO
from datetime import date

def num_to_words_inr(n):
    ones = [
        "", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine",
        "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen",
        "Seventeen", "Eighteen", "Nineteen"
    ]
    tens = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]

    def convert_below_1000(num):
        if num == 0:
            return ""
        elif num < 20:
            return ones[num]
        elif num < 100:
            return tens[num // 10] + (" " + ones[num % 10] if num % 10 != 0 else "")
        else:
            return ones[num // 100] + " Hundred" + (" " + convert_below_1000(num % 100) if num % 100 != 0 else "")

    rupees = int(round(n))
    if rupees == 0:
        return "Zero Rupees Only"

    parts = []
    crore = rupees // 10000000
    rupees %= 10000000
    lakh = rupees // 100000
    rupees %= 100000
    thousand = rupees // 1000
    rupees %= 1000
    remainder = rupees

    if crore:
        parts.append(convert_below_1000(crore) + " Crore")
    if lakh:
        parts.append(convert_below_1000(lakh) + " Lakh")
    if thousand:
        parts.append(convert_below_1000(thousand) + " Thousand")
    if remainder:
        parts.append(convert_below_1000(remainder))

    return " ".join(parts) + " Rupees Only"


def generate_invoice_pdf(data):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    NAVY_BLUE = colors.HexColor("#1B2A59")
    RED_ACCENT = colors.HexColor("#B22222")
    LIGHT_BG = colors.HexColor("#F2F4F8")
    TEXT_DARK = colors.HexColor("#111827")

    left = 28
    right = width - 28
    top = height - 28
    bottom = 28
    box_w = right - left

    # --- 1. OUTER BORDER & HEADER ---
    c.setStrokeColor(NAVY_BLUE)
    c.setLineWidth(1.5)
    c.rect(left, bottom, box_w, top - bottom)

    header_h = 88
    c.setFillColor(LIGHT_BG)
    c.rect(left, top - header_h, box_w, header_h, fill=1, stroke=1)

    c.setFillColor(NAVY_BLUE)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(left + 8, top - 14, "GSTIN: 09AGBPG4377R1ZR")
    c.drawCentredString(width / 2, top - 14, "TAX INVOICE")
    c.drawRightString(right - 8, top - 14, "Mob.: 9837063899")

    c.setFillColor(RED_ACCENT)
    c.setFont("Helvetica-Bold", 21)
    c.drawCentredString(width / 2, top - 38, "SHYAMJEE REFRIGERATION")

    c.setFillColor(NAVY_BLUE)
    c.setFont("Helvetica", 7.8)
    c.drawCentredString(width / 2, top - 51, "Suppliers :- Ammonia Valves & Fittings, Ammonia Compressor's Spare Parts for")
    c.drawCentredString(width / 2, top - 61, "KIRLOSKAR, METALEX, ACCELSABROE, ICE PLANT & COLD STORAGE EQUIPMENTS.")

    addr_h = 16
    c.setFillColor(NAVY_BLUE)
    c.rect(left, top - header_h, box_w, addr_h, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 8)
    c.drawCentredString(width / 2, top - header_h + 4.5, "OLD ROADWAYS CHECK POST, TERI BAGIA, HATHRAS ROAD, AGRA-282 006")

    # --- 2. INVOICE & TRANSPORT DETAILS ---
    y_curr = top - header_h
    inv_h = 56
    mid_x = left + (box_w * 0.52)

    c.setStrokeColor(NAVY_BLUE)
    c.setLineWidth(1)
    c.rect(left, y_curr - inv_h, box_w, inv_h)
    c.line(mid_x, y_curr, mid_x, y_curr - inv_h)

    c.setFillColor(NAVY_BLUE)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(left + 8, y_curr - 18, "Invoice No. :")
    c.setFillColor(TEXT_DARK)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(left + 72, y_curr - 18, data["invoice_no"])

    c.setFillColor(NAVY_BLUE)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(left + 8, y_curr - 42, "Invoice Date :")
    c.setFillColor(TEXT_DARK)
    c.setFont("Helvetica", 9.5)
    c.drawString(left + 72, y_curr - 42, data["invoice_date"])

    t_labels = [
        ("Transport Name :", data["transport_name"], 13),
        ("Vehicle No. :", data["vehicle_no"], 26),
        ("G.R. No. :", data["gr_no"], 39),
        ("Date :", data["transport_date"], 52),
    ]
    for lbl, val, offset in t_labels:
        c.setFillColor(NAVY_BLUE)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(mid_x + 8, y_curr - offset, lbl)
        c.setFillColor(TEXT_DARK)
        c.setFont("Helvetica", 8.5)
        c.drawString(mid_x + 82, y_curr - offset, val)

    # --- 3. RECIPIENT & CONSIGNEE DETAILS ---
    y_curr -= inv_h
    party_h = 92
    c.rect(left, y_curr - party_h, box_w, party_h)
    c.line(mid_x, y_curr, mid_x, y_curr - party_h)

    c.setFillColor(NAVY_BLUE)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(left + 8, y_curr - 13, "Details of Recipient (Purchaser)")

    rec_fields = [
        ("Name :", data["bill_name"], 28),
        ("Address :", data["bill_address"], 43),
        ("State :", data["bill_state"], 58),
        ("State Code :", data["bill_state_code"], 73),
        ("GSTIN/UIN :", data["bill_gstin"], 86),
    ]
    for lbl, val, offset in rec_fields:
        c.setFillColor(NAVY_BLUE)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(left + 8, y_curr - offset, lbl)
        c.setFillColor(TEXT_DARK)
        c.setFont("Helvetica", 8.5)
        c.drawString(left + 64, y_curr - offset, val)

    c.setFillColor(NAVY_BLUE)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(mid_x + 8, y_curr - 13, "Delivery Place of Supply of Goods")

    ship_fields = [
        ("Name :", data["ship_name"], 28),
        ("Address :", data["ship_address"], 43),
        ("State :", data["ship_state"], 58),
        ("State Code :", data["ship_state_code"], 73),
        ("GSTIN/UIN :", data["ship_gstin"], 86),
    ]
    for lbl, val, offset in ship_fields:
        c.setFillColor(NAVY_BLUE)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(mid_x + 8, y_curr - offset, lbl)
        c.setFillColor(TEXT_DARK)
        c.setFont("Helvetica", 8.5)
        c.drawString(mid_x + 64, y_curr - offset, val)

    # --- 4. ITEMS TABLE ---
    y_curr -= party_h
    tbl_header_h = 26
    tbl_body_h = 310
    tbl_bottom = y_curr - tbl_header_h - tbl_body_h

    col_sno = left
    col_desc = left + 34
    col_hsn = left + 275
    col_qty = left + 335
    col_rate = left + 385
    col_amt = left + 450

    c.setFillColor(LIGHT_BG)
    c.rect(left, y_curr - tbl_header_h, box_w, tbl_header_h, fill=1, stroke=1)
    c.rect(left, tbl_bottom, box_w, tbl_body_h, fill=0, stroke=1)

    for x_pos in [col_desc, col_hsn, col_qty, col_rate, col_amt]:
        c.line(x_pos, y_curr, x_pos, tbl_bottom)

    c.setFillColor(NAVY_BLUE)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawCentredString((col_sno + col_desc) / 2, y_curr - 16, "S.No.")
    c.drawCentredString((col_desc + col_hsn) / 2, y_curr - 16, "Description of Goods")
    c.drawCentredString((col_hsn + col_qty) / 2, y_curr - 12, "HSN")
    c.drawCentredString((col_hsn + col_qty) / 2, y_curr - 21, "Code")
    c.drawCentredString((col_qty + col_rate) / 2, y_curr - 16, "Qty.")
    c.drawCentredString((col_rate + col_amt) / 2, y_curr - 16, "Rate")
    c.drawCentredString((col_amt + right) / 2, y_curr - 12, "Net Taxable")
    c.drawCentredString((col_amt + right) / 2, y_curr - 21, "Value of Goods")

    row_y = y_curr - tbl_header_h - 15
    c.setFillColor(TEXT_DARK)
    c.setFont("Helvetica", 8.5)
    for idx, item in enumerate(data["items"], start=1):
        c.drawCentredString((col_sno + col_desc) / 2, row_y, str(idx))
        c.drawString(col_desc + 6, row_y, item["desc"][:46])
        c.drawCentredString((col_hsn + col_qty) / 2, row_y, item["hsn"])
        c.drawCentredString((col_qty + col_rate) / 2, row_y, f"{item['qty']:g}")
        c.drawRightString(col_amt - 6, row_y, f"{item['rate']:,.2f}")
        c.drawRightString(right - 6, row_y, f"{item['amount']:,.2f}")
        row_y -= 18

    # --- 5. SUMMARY, TAXES & BANK DETAILS ---
    y_curr = tbl_bottom
    summary_h = 132
    split_x = col_hsn + 20

    c.rect(left, y_curr - summary_h, box_w, summary_h)
    c.line(split_x, y_curr, split_x, y_curr - summary_h)

    row_ref_y = y_curr - 24
    row_words_y = y_curr - 76
    c.line(left, row_ref_y, split_x, row_ref_y)
    c.line(left, row_words_y, split_x, row_words_y)

    c.setFillColor(NAVY_BLUE)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(left + 8, y_curr - 15, "Electronics Reference No. :")
    c.setFillColor(TEXT_DARK)
    c.setFont("Helvetica", 8.5)
    c.drawString(left + 115, y_curr - 15, data["elec_ref"])

    c.setFillColor(NAVY_BLUE)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(left + 8, row_ref_y - 13, "Rupees in words :")
    c.setFillColor(TEXT_DARK)
    c.setFont("Helvetica-Bold", 8.2)
    words_text = num_to_words_inr(data["grand_total"])
    if len(words_text) > 48:
        c.drawString(left + 8, row_ref_y - 27, words_text[:48])
        c.drawString(left + 8, row_ref_y - 39, words_text[48:])
    else:
        c.drawString(left + 8, row_ref_y - 27, words_text)

    c.setFillColor(NAVY_BLUE)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(left + 8, row_words_y - 14, "Bank Details :")
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(left + 72, row_words_y - 14, "STATE BANK OF INDIA")
    c.setFont("Helvetica", 8)
    c.drawString(left + 72, row_words_y - 26, "Foundry Nagar, Agra")
    c.setFont("Helvetica-Bold", 8)
    c.drawString(left + 8, row_words_y - 40, "A/c. No. 10197087084   IFSC : SBIN0005717")
    tax_rows = [
        ("Total Value of Supply of Goods Before GST", f"{data['subtotal']:,.2f}", False),
        (f"SGST @ {data['sgst_rate']:g}%", f"{data['sgst_amt']:,.2f}", False),
        (f"CGST @ {data['cgst_rate']:g}%", f"{data['cgst_amt']:,.2f}", False),
        (f"IGST @ {data['igst_rate']:g}%", f"{data['igst_amt']:,.2f}", False),
        ("Tax Payable on Reverse Charge if Any", data["reverse_charge"], False),
        ("Other Charges if Any", f"{data['other_charges']:,.2f}", False),
        ("Grand Total of Invoice", f"{data['grand_total']:,.2f}", True),
    ]

     r_step = summary_h / len(tax_rows)
     val_col_x = col_amt
     c.line(val_col_x, y_curr, val_col_x, y_curr - summary_h)

     for i, (label, val_str, is_bold) in enumerate(tax_rows):
        ry_top = y_curr - (i * r_step)
        ry_bot = ry_top - r_step
        if i > 0:
            c.line(split_x, ry_top, right, ry_top)
        if is_bold:
            c.setFillColor(LIGHT_BG)
            c.rect(split_x, ry_bot, right - split_x, r_step, fill=1, stroke=1)
            c.line(val_col_x, ry_top, val_col_x, ry_bot)
        c.setFillColor(NAVY_BLUE)
        c.setFont("Helvetica-Bold", 8.2 if is_bold else 7.6)
        c.drawString(split_x + 6, ry_bot + 5.5, label)
        c.setFillColor(TEXT_DARK)
        c.setFont("Helvetica-Bold" if is_bold else "Helvetica", 8.5 if is_bold else 8.2)
        c.drawRightString(right - 6, ry_bot + 5.5, val_str)

    # 6. FOOTER & SIGNATURE
    y_curr -= summary_h
    footer_h = y_curr - bottom
    c.rect(left, bottom, box_w, footer_h)

    c.setFillColor(NAVY_BLUE)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(left + 8, y_curr - 14, "E.&O.E.")
    c.setFont("Helvetica", 7.8)
    c.drawString(left + 8, y_curr - 26, "Goods once sold will not be taken back or exchanged.")
    c.drawString(left + 8, y_curr - 37, "Subject to Agra Jurisdiction only.")

    c.setFillColor(RED_ACCENT)
    c.setFont("Helvetica-Bold", 9)
    c.drawRightString(right - 10, y_curr - 15, "For SHYAMJEE REFRIGERATION")

    c.setFillColor(NAVY_BLUE)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawRightString(right - 10, bottom + 10, "Auth. Signatory")

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer

st.set_page_config(page_title="Shyamjee Refrigeration - Tax Invoice", layout="wide")
st.title("Shyamjee Refrigeration — Digital Tax Invoice")

with st.expander("1. Invoice & Transport Details", expanded=True):
    c1, c2, c3 = st.columns(3)
    with c1:
        invoice_no = st.text_input("Invoice No. (Enter manually or leave blank)", value="", placeholder="e.g., 116")
        invoice_date = st.text_input("Invoice Date", value=date.today().strftime("%d-%m-%Y"))
    with c2:
        transport_name = st.text_input("Transport Name", value="")
        vehicle_no = st.text_input("Vehicle No.", value="")
    with c3:
        gr_no = st.text_input("G.R. No.", value="")
        transport_date = st.text_input("Transport Date", value="")

with st.expander("2. Purchaser & Delivery Details", expanded=True):
    col_bill, col_ship = st.columns(2)
    with col_bill:
        st.subheader("Details of Recipient (Purchaser)")
        bill_name = st.text_input("Purchaser Name")
        bill_address = st.text_input("Purchaser Address")
        b1, b2 = st.columns(2)
        bill_state = b1.text_input("Purchaser State", value="Uttar Pradesh")
        bill_state_code = b2.text_input("Purchaser State Code", value="09")
        bill_gstin = st.text_input("Purchaser GSTIN/UIN")
    with col_ship:
        st.subheader("Delivery Place of Supply of Goods")
        same_as_bill = st.checkbox("Same as Purchaser Details", value=True)
        if same_as_bill:
            ship_name, ship_address, ship_state, ship_state_code, ship_gstin = bill_name, bill_address, bill_state, bill_state_code, bill_gstin
            st.info("Using Purchaser details for Delivery Place.")
        else:
            ship_name = st.text_input("Delivery Name")
            ship_address = st.text_input("Delivery Address")
            s1, s2 = st.columns(2)
            ship_state = s1.text_input("Delivery State", value="Uttar Pradesh")
            ship_state_code = s2.text_input("Delivery State Code", value="09")
            ship_gstin = st.text_input("Delivery GSTIN/UIN")

with st.expander("3. Goods / Spare Parts Items", expanded=True):
    if "inv_items" not in st.session_state:
        st.session_state.inv_items = [{"desc": "", "hsn": "", "qty": 1.0, "rate": 0.0}]
    for i, item in enumerate(st.session_state.inv_items):
        ic1, ic2, ic3, ic4, ic5 = st.columns([4, 1.5, 1.2, 1.5, 0.6])
        item["desc"] = ic1.text_input(f"Description #{i+1}", value=item["desc"], key=f"desc_{i}")
        item["hsn"] = ic2.text_input("HSN Code", value=item["hsn"], key=f"hsn_{i}")
        item["qty"] = ic3.number_input("Qty.", min_value=0.0, value=float(item["qty"]), step=1.0, key=f"qty_{i}")
        item["rate"] = ic4.number_input("Rate", min_value=0.0, value=float(item["rate"]), step=10.0, key=f"rate_{i}")
        if ic5.button("X", key=f"del_{i}") and len(st.session_state.inv_items) > 1:
            st.session_state.inv_items.pop(i)
            st.rerun()
    if st.button("+ Add Another Item"):
        st.session_state.inv_items.append({"desc": "", "hsn": "", "qty": 1.0, "rate": 0.0})
        st.rerun()

with st.expander("4. Taxes & Other Charges", expanded=True):
    t1, t2, t3, t4, t5 = st.columns(5)
    sgst_rate = t1.number_input("SGST (%)", min_value=0.0, max_value=50.0, value=9.0, step=0.5)
    cgst_rate = t2.number_input("CGST (%)", min_value=0.0, max_value=50.0, value=9.0, step=0.5)
    igst_rate = t3.number_input("IGST (%)", min_value=0.0, max_value=50.0, value=0.0, step=0.5)
    other_charges = t4.number_input("Other Charges (Rs.)", min_value=0.0, value=0.0, step=10.0)
    reverse_charge = t5.selectbox("Reverse Charge", ["No", "Yes"])
    elec_ref = st.text_input("Electronics Reference No. (IRN / Ack No.)", value="")

valid_items = []
subtotal = 0.0
for it in st.session_state.inv_items:
    if it["desc"].strip() or it["rate"] > 0:
        amt = round(it["qty"] * it["rate"], 2)
        subtotal += amt
        valid_items.append({**it, "amount": amt})

sgst_amt = round(subtotal * (sgst_rate / 100.0), 2)
cgst_amt = round(subtotal * (cgst_rate / 100.0), 2)
igst_amt = round(subtotal * (igst_rate / 100.0), 2)
grand_total = round(subtotal + sgst_amt + cgst_amt + igst_amt + other_charges, 2)

st.divider()
m1, m2, m3 = st.columns(3)
m1.metric("Taxable Value", f"Rs. {subtotal:,.2f}")
m2.metric("Total GST", f"Rs. {(sgst_amt + cgst_amt + igst_amt):,.2f}")
m3.metric("Grand Total", f"Rs. {grand_total:,.2f}")

invoice_data = {
    "invoice_no": invoice_no, "invoice_date": invoice_date,
    "transport_name": transport_name, "vehicle_no": vehicle_no,
    "gr_no": gr_no, "transport_date": transport_date,
    "bill_name": bill_name, "bill_address": bill_address,
    "bill_state": bill_state, "bill_state_code": bill_state_code, "bill_gstin": bill_gstin,
    "ship_name": ship_name, "ship_address": ship_address,
    "ship_state": ship_state, "ship_state_code": ship_state_code, "ship_gstin": ship_gstin,
    "items": valid_items, "elec_ref": elec_ref, "subtotal": subtotal,
    "sgst_rate": sgst_rate, "sgst_amt": sgst_amt,
    "cgst_rate": cgst_rate, "cgst_amt": cgst_amt,
    "igst_rate": igst_rate, "igst_amt": igst_amt,
    "reverse_charge": reverse_charge, "other_charges": other_charges,
    "grand_total": grand_total,
}

pdf_bytes = generate_invoice_pdf(invoice_data)
st.download_button("Download Tax Invoice PDF", data=pdf_bytes, file_name=f"Tax_Invoice_{invoice_no.strip() or 'Blank'}.pdf", mime="application/pdf", type="primary")
