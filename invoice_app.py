import streamlit as st
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from io import BytesIO
from datetime import date
import json
import os
import urllib.request

DATA_FILE = "shyamjee_saved_data.json"

GST_STATE_CODES = {
    "01": "Jammu and Kashmir", "02": "Himachal Pradesh", "03": "Punjab",
    "04": "Chandigarh", "05": "Uttarakhand", "06": "Haryana", "07": "Delhi",
    "08": "Rajasthan", "09": "Uttar Pradesh", "10": "Bihar", "11": "Sikkim",
    "12": "Arunachal Pradesh", "13": "Nagaland", "14": "Manipur", "15": "Mizoram",
    "16": "Tripura", "17": "Meghalaya", "18": "Assam", "19": "West Bengal",
    "20": "Jharkhand", "21": "Odisha", "22": "Chhattisgarh", "23": "Madhya Pradesh",
    "24": "Gujarat", "26": "Dadra and Nagar Haveli and Daman and Diu",
    "27": "Maharashtra", "29": "Karnataka", "30": "Goa", "31": "Lakshadweep",
    "32": "Kerala", "33": "Tamil Nadu", "34": "Puducherry",
    "35": "Andaman and Nicobar Islands", "36": "Telangana", "37": "Andhra Pradesh",
    "38": "Ladakh", "97": "Other Territory"
}

def load_saved_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"parties": {}, "hsn_map": {}}

def save_data_to_disk(data_dict):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data_dict, f, indent=2)
    except Exception:
        pass

def fetch_gstin_online(gstin):
    gstin = gstin.strip().upper()
    if len(gstin) != 15:
        return None
    urls = [
        f"https://gstincheck.co.in{gstin}",
        f"https://appyflow.in{gstin}",
    ]
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=4) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
                if isinstance(raw, dict) and raw.get("flag") and isinstance(raw.get("data"), dict):
                    d = raw["data"]
                    name = d.get("tradeNam") or d.get("lgnm") or ""
                    addr_obj = d.get("pradr", {}).get("addr", {})
                    parts = [
                        addr_obj.get("bno", ""), addr_obj.get("flno", ""),
                        addr_obj.get("bnm", ""), addr_obj.get("st", ""),
                        addr_obj.get("loc", ""), addr_obj.get("dst", ""),
                        addr_obj.get("pncd", "")
                    ]
                    address = ", ".join([p.strip() for p in parts if p and str(p).strip()])
                    if name or address:
                        return {"name": name.strip(), "address": address.strip()}
                if isinstance(raw, dict) and "taxpayerInfo" in raw:
                    info = raw["taxpayerInfo"]
                    name = info.get("tradeNam") or info.get("lgnm") or ""
                    addr_obj = info.get("pradr", {}).get("addr", {})
                    parts = [
                        addr_obj.get("bno", ""), addr_obj.get("st", ""),
                        addr_obj.get("loc", ""), addr_obj.get("dst", ""),
                        addr_obj.get("pncd", "")
                    ]
                    address = ", ".join([p.strip() for p in parts if p and str(p).strip()])
                    if name or address:
                        return {"name": name.strip(), "address": address.strip()}
        except Exception:
            continue
    return None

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

    # 1. OUTER BORDER & HEADER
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

    # 2. INVOICE & TRANSPORT DETAILS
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

    # 3. RECIPIENT & CONSIGNEE DETAILS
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
        c.drawString(left + 64, y_curr - offset, val[:42])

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
        c.drawString(mid_x + 64, y_curr - offset, val[:38])

    # 4. ITEMS TABLE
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
# 5. SUMMARY, TAXES & BANK DETAILS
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

--- STREAMLIT UI & MEMORY INITIALIZATION ---

st.set_page_config(page_title="Shyamjee Refrigeration - Tax Invoice", layout="wide")
if "saved_db" not in st.session_state:
st.session_state.saved_db = load_saved_data()
if "bill_gstin" not in st.session_state:
st.session_state.bill_gstin = ""
if "bill_name" not in st.session_state:
st.session_state.bill_name = ""
if "bill_address" not in st.session_state:
st.session_state.bill_address = ""
if "bill_state" not in st.session_state:
st.session_state.bill_state = "Uttar Pradesh"
if "bill_state_code" not in st.session_state:
st.session_state.bill_state_code = "09"
if "last_looked_up_gstin" not in st.session_state:
st.session_state.last_looked_up_gstin = ""
with st.sidebar:
st.header("Saved Parties & HSN Memory")
st.caption(f"Saved Parties: {len(st.session_state.saved_db['parties'])} | Saved HSN Items: {len(st.session_state.saved_db['hsn_map'])}")
backup_json = json.dumps(st.session_state.saved_db, indent=2)
st.download_button(
"Download Memory Backup",
data=backup_json,
file_name="shyamjee_party_hsn_backup.json",
mime="application/json"
)
uploaded_backup = st.file_uploader("Restore Memory Backup", type=["json"])
if uploaded_backup is not None:
try:
restored = json.load(uploaded_backup)
if "parties" in restored and "hsn_map" in restored:
st.session_state.saved_db = restored
save_data_to_disk(restored)
st.success("Parties & HSN codes restored!")
except Exception:
st.error("Invalid backup file.")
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
saved_parties = st.session_state.saved_db["parties"]
if saved_parties:
party_options = ["-- Select Saved Party or Enter GSTIN Below --"] + [
f"{info.get('name', 'Party')} ({gst})" for gst, info in saved_parties.items()
]
selected_party = st.selectbox("Quick Fill from Saved Parties", party_options)
if selected_party != party_options[0]:
sel_gst = selected_party.split("(")[-1].replace(")", "").strip()
if sel_gst in saved_parties and st.session_state.last_looked_up_gstin != f"SEL_{sel_gst}":
p_info = saved_parties[sel_gst]
st.session_state.bill_gstin = sel_gst
st.session_state.bill_name = p_info.get("name", "")
st.session_state.bill_address = p_info.get("address", "")
st.session_state.bill_state = p_info.get("state", "Uttar Pradesh")
st.session_state.bill_state_code = p_info.get("state_code", sel_gst[:2])
st.session_state.last_looked_up_gstin = f"SEL_{sel_gst}"
st.rerun()
gst_col1, gst_col2 = st.columns([3, 1])
entered_gstin = gst_col1.text_input(
"Purchaser GSTIN/UIN (Auto-fills Name, Address & State)",
key="bill_gstin",
placeholder="Enter 15-digit GSTIN"
).strip().upper()
lookup_clicked = gst_col2.button("Fetch GST", use_container_width=True)
if len(entered_gstin) == 15 and (entered_gstin != st.session_state.last_looked_up_gstin or lookup_clicked):
st.session_state.last_looked_up_gstin = entered_gstin
st_code = entered_gstin[:2]
if st_code in GST_STATE_CODES:
st.session_state.bill_state_code = st_code
st.session_state.bill_state = GST_STATE_CODES[st_code]
if entered_gstin in saved_parties and not lookup_clicked:
p_info = saved_parties[entered_gstin]
st.session_state.bill_name = p_info.get("name", "")
st.session_state.bill_address = p_info.get("address", "")
st.toast("Loaded party details from saved memory!")
st.rerun()
else:
fetched = fetch_gstin_online(entered_gstin)
if fetched:
st.session_state.bill_name = fetched["name"]
st.session_state.bill_address = fetched["address"]
st.session_state.saved_db["parties"][entered_gstin] = {
"name": fetched["name"],
"address": fetched["address"],
"state": st.session_state.bill_state,
"state_code": st.session_state.bill_state_code,
}
save_data_to_disk(st.session_state.saved_db)
st.toast("GST details fetched & saved!")
st.rerun()
else:
st.info("State & State Code auto-filled. Enter Name & Address once—it will auto-save for future bills.")
bill_name = st.text_input("Purchaser Name", key="bill_name")
bill_address = st.text_input("Purchaser Address", key="bill_address")
b1, b2 = st.columns(2)
bill_state = b1.text_input("Purchaser State", key="bill_state")
bill_state_code = b2.text_input("Purchaser State Code", key="bill_state_code")
if len(entered_gstin) == 15 and bill_name.strip():
existing = saved_parties.get(entered_gstin, {})
if existing.get("name") != bill_name.strip() or existing.get("address") != bill_address.strip():
st.session_state.saved_db["parties"][entered_gstin] = {
"name": bill_name.strip(),
"address": bill_address.strip(),
"state": bill_state.strip(),
"state_code": bill_state_code.strip(),
}
save_data_to_disk(st.session_state.saved_db)
with col_ship:
st.subheader("Delivery Place of Supply of Goods")
same_as_bill = st.checkbox("Same as Purchaser Details", value=True)
if same_as_bill:
ship_name, ship_address, ship_state, ship_state_code, ship_gstin = (
bill_name, bill_address, bill_state, bill_state_code, entered_gstin
)
st.info("Using Purchaser details for Delivery Place.")
else:
ship_name = st.text_input("Delivery Name")
ship_address = st.text_input("Delivery Address")
s1, s2 = st.columns(2)
ship_state = s1.text_input("Delivery State", value="Uttar Pradesh")
ship_state_code = s2.text_input("Delivery State Code", value="09")
ship_gstin = st.text_input("Delivery GSTIN/UIN")
with st.expander("3. Goods / Spare Parts Items (Auto-Remembers HSN Codes)", expanded=True):
if "inv_items" not in st.session_state:
st.session_state.inv_items = [{"desc": "", "hsn": "", "qty": 1.0, "rate": 0.0, "last_desc": ""}]
hsn_map = st.session_state.saved_db["hsn_map"]
for i, item in enumerate(st.session_state.inv_items):
ic1, ic2, ic3, ic4, ic5 = st.columns([4, 1.5, 1.2, 1.5, 0.6])
new_desc = ic1.text_input(f"Description #{i+1}", value=item["desc"], key=f"desc_{i}")
clean_key = new_desc.strip().lower()
if clean_key and clean_key != item.get("last_desc", ""):
item["last_desc"] = clean_key
if clean_key in hsn_map:
item["hsn"] = hsn_map[clean_key]
st.session_state[f"hsn_{i}"] = hsn_map[clean_key]
new_hsn = ic2.text_input("HSN Code", value=item["hsn"], key=f"hsn_{i}")
if clean_key and new_hsn.strip():
if hsn_map.get(clean_key) != new_hsn.strip():
st.session_state.saved_db["hsn_map"][clean_key] = new_hsn.strip()
save_data_to_disk(st.session_state.saved_db)
item["desc"] = new_desc
item["hsn"] = new_hsn
item["qty"] = ic3.number_input("Qty.", min_value=0.0, value=float(item["qty"]), step=1.0, key=f"qty_{i}")
item["rate"] = ic4.number_input("Rate", min_value=0.0, value=float(item["rate"]), step=10.0, key=f"rate_{i}")
if ic5.button("X", key=f"del_{i}") and len(st.session_state.inv_items) > 1:
st.session_state.inv_items.pop(i)
st.rerun()
if st.button("+ Add Another Item"):
st.session_state.inv_items.append({"desc": "", "hsn": "", "qty": 1.0, "rate": 0.0, "last_desc": ""})
st.rerun()
with st.expander("4. Taxes & Other Charges", expanded=True):
t1, t2, t3, t4, t5 = st.columns(5)
default_intra = (bill_state_code.strip() == "09" or bill_state_code.strip() == "")
sgst_rate = t1.number_input("SGST (%)", min_value=0.0, max_value=50.0, value=9.0 if default_intra else 0.0, step=0.5)
cgst_rate = t2.number_input("CGST (%)", min_value=0.0, max_value=50.0, value=9.0 if default_intra else 0.0, step=0.5)
igst_rate = t3.number_input("IGST (%)", min_value=0.0, max_value=50.0, value=0.0 if default_intra else 18.0, step=0.5)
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
"bill_state": bill_state, "bill_state_code": bill_state_code, "bill_gstin": entered_gstin,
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
