import streamlit as st
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from io import BytesIO
from datetime import date
import json, os, urllib.request

DATA_FILE = "shyamjee_saved_data.json"
GST_STATES = {
    "01": "Jammu and Kashmir", "02": "Himachal Pradesh", "03": "Punjab", "04": "Chandigarh",
    "05": "Uttarakhand", "06": "Haryana", "07": "Delhi", "08": "Rajasthan",
    "09": "Uttar Pradesh", "10": "Bihar", "11": "Sikkim", "12": "Arunachal Pradesh",
    "13": "Nagaland", "14": "Manipur", "15": "Mizoram", "16": "Tripura",
    "17": "Meghalaya", "18": "Assam", "19": "West Bengal", "20": "Jharkhand",
    "21": "Odisha", "22": "Chhattisgarh", "23": "Madhya Pradesh", "24": "Gujarat",
    "26": "Dadra and Nagar Haveli and Daman and Diu", "27": "Maharashtra", "29": "Karnataka",
    "30": "Goa", "31": "Lakshadweep", "32": "Kerala", "33": "Tamil Nadu",
    "34": "Puducherry", "35": "Andaman and Nicobar Islands", "36": "Telangana",
    "37": "Andhra Pradesh", "38": "Ladakh", "97": "Other Territory"
}

def load_db():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"parties": {}, "hsn_map": {}}

def save_db(db):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(db, f, indent=2)
    except Exception:
        pass

def fetch_gstin(gstin):
    gstin = gstin.strip().upper()
    if len(gstin) != 15:
        return None
    for url in [f"https://gstincheck.co.in{gstin}", f"https://appyflow.in{gstin}"]:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=4) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
                d = raw.get("data") if isinstance(raw, dict) and raw.get("flag") else raw.get("taxpayerInfo") if isinstance(raw, dict) else None
                if isinstance(d, dict):
                    name = (d.get("tradeNam") or d.get("lgnm") or "").strip()
                    a = d.get("pradr", {}).get("addr", {})
                    addr = ", ".join([str(a.get(k, "")).strip() for k in ["bno", "flno", "bnm", "st", "loc", "dst", "pncd"] if a.get(k)])
                    if name or addr:
                        return {"name": name, "address": addr}
        except Exception:
            continue
    return None

def num_to_words(n):
    ones = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten",
            "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen"]
    tens = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]
    def sub(num):
        if num == 0: return ""
        if num < 20: return ones[num]
        if num < 100: return tens[num // 10] + (" " + ones[num % 10] if num % 10 else "")
        return ones[num // 100] + " Hundred" + (" " + sub(num % 100) if num % 100 else "")
    r = int(round(n))
    if r == 0: return "Zero Rupees Only"
    parts = []
    for unit, div in [("Crore", 10000000), ("Lakh", 100000), ("Thousand", 1000)]:
        if r // div:
            parts.append(sub(r // div) + " " + unit)
            r %= div
    if r: parts.append(sub(r))
    return " ".join(parts) + " Rupees Only"

def generate_pdf(data):
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4
    NAVY, RED, BG, DARK = colors.HexColor("#1B2A59"), colors.HexColor("#B22222"), colors.HexColor("#F2F4F8"), colors.HexColor("#111827")
    l, r, t, b = 28, w - 28, h - 28, 28
    bw = r - l

    c.setStrokeColor(NAVY); c.setLineWidth(1.5); c.rect(l, b, bw, t - b)
    hh = 88
    c.setFillColor(BG); c.rect(l, t - hh, bw, hh, fill=1, stroke=1)
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 8.5)
    c.drawString(l + 8, t - 14, "GSTIN: 09AGBPG4377R1ZR")
    c.drawCentredString(w / 2, t - 14, "TAX INVOICE")
    c.drawRightString(r - 8, t - 14, "Mob.: 9837063899")
    c.setFillColor(RED); c.setFont("Helvetica-Bold", 21)
    c.drawCentredString(w / 2, t - 38, "SHYAMJEE REFRIGERATION")
    c.setFillColor(NAVY); c.setFont("Helvetica", 7.8)
    c.drawCentredString(w / 2, t - 51, "Suppliers :- Ammonia Valves & Fittings, Ammonia Compressor's Spare Parts for")
    c.drawCentredString(w / 2, t - 61, "KIRLOSKAR, METALEX, ACCELSABROE, ICE PLANT & COLD STORAGE EQUIPMENTS.")
    c.setFillColor(NAVY); c.rect(l, t - hh, bw, 16, fill=1, stroke=1)
    c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 8)
    c.drawCentredString(w / 2, t - hh + 4.5, "OLD ROADWAYS CHECK POST, TERI BAGIA, HATHRAS ROAD, AGRA-282 006")

    yc = t - hh; ih = 56; mx = l + bw * 0.52
    c.setStrokeColor(NAVY); c.setLineWidth(1); c.rect(l, yc - ih, bw, ih); c.line(mx, yc, mx, yc - ih)
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 9); c.drawString(l + 8, yc - 18, "Invoice No. :")
    c.setFillColor(DARK); c.setFont("Helvetica-Bold", 11); c.drawString(l + 72, yc - 18, data["invoice_no"])
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 9); c.drawString(l + 8, yc - 42, "Invoice Date :")
    c.setFillColor(DARK); c.setFont("Helvetica", 9.5); c.drawString(l + 72, yc - 42, data["invoice_date"])
    for lbl, val, off in [("Transport Name :", data["transport_name"], 13), ("Vehicle No. :", data["vehicle_no"], 26), ("G.R. No. :", data["gr_no"], 39), ("Date :", data["transport_date"], 52)]:
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 8); c.drawString(mx + 8, yc - off, lbl)
        c.setFillColor(DARK); c.setFont("Helvetica", 8.5); c.drawString(mx + 82, yc - off, val)

    yc -= ih; ph = 92
    c.rect(l, yc - ph, bw, ph); c.line(mx, yc, mx, yc - ph)
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 8.5)
    c.drawString(l + 8, yc - 13, "Details of Recipient (Purchaser)")
    c.drawString(mx + 8, yc - 13, "Delivery Place of Supply of Goods")
    for lbl, val, off in [("Name :", data["bill_name"], 28), ("Address :", data["bill_address"], 43), ("State :", data["bill_state"], 58), ("State Code :", data["bill_state_code"], 73), ("GSTIN/UIN :", data["bill_gstin"], 86)]:
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 8); c.drawString(l + 8, yc - off, lbl)
        c.setFillColor(DARK); c.setFont("Helvetica", 8.5); c.drawString(l + 64, yc - off, val[:42])
    for lbl, val, off in [("Name :", data["ship_name"], 28), ("Address :", data["ship_address"], 43), ("State :", data["ship_state"], 58), ("State Code :", data["ship_state_code"], 73), ("GSTIN/UIN :", data["ship_gstin"], 86)]:
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 8); c.drawString(mx + 8, yc - off, lbl)
        c.setFillColor(DARK); c.setFont("Helvetica", 8.5); c.drawString(mx + 64, yc - off, val[:38])

    yc -= ph; thh = 26; tbh = 310; tb = yc - thh - tbh
    cs, cd, ch, cq, cr, ca = l, l + 34, l + 275, l + 335, l + 385, l + 450
    c.setFillColor(BG); c.rect(l, yc - thh, bw, thh, fill=1, stroke=1); c.rect(l, tb, bw, tbh, fill=0, stroke=1)
    for xp in [cd, ch, cq, cr, ca]:
        c.line(xp, yc, xp, tb)
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 8.5)
    c.drawCentredString((cs + cd) / 2, yc - 16, "S.No.")
    c.drawCentredString((cd + ch) / 2, yc - 16, "Description of Goods")
    c.drawCentredString((ch + cq) / 2, yc - 12, "HSN"); c.drawCentredString((ch + cq) / 2, yc - 21, "Code")
    c.drawCentredString((cq + cr) / 2, yc - 16, "Qty.")
    c.drawCentredString((cr + ca) / 2, yc - 16, "Rate")
    c.drawCentredString((ca + r) / 2, yc - 12, "Net Taxable"); c.drawCentredString((ca + r) / 2, yc - 21, "Value of Goods")

    ry = yc - thh - 15; c.setFillColor(DARK); c.setFont("Helvetica", 8.5)
    for idx, it in enumerate(data["items"], 1):
        c.drawCentredString((cs + cd) / 2, ry, str(idx))
        c.drawString(cd + 6, ry, it["desc"][:46])
        c.drawCentredString((ch + cq) / 2, ry, it["hsn"])
        c.drawCentredString((cq + cr) / 2, ry, f"{it['qty']:g}")
        c.drawRightString(ca - 6, ry, f"{it['rate']:,.2f}")
        c.drawRightString(r - 6, ry, f"{it['amount']:,.2f}")
        ry -= 18

    yc = tb; sh = 132; sx = ch + 20
    c.rect(l, yc - sh, bw, sh); c.line(sx, yc, sx, yc - sh)
    rry, rwy = yc - 24, yc - 76
    c.line(l, rry, sx, rry); c.line(l, rwy, sx, rwy)
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 8); c.drawString(l + 8, yc - 15, "Electronics Reference No. :")
    c.setFillColor(DARK); c.setFont("Helvetica", 8.5); c.drawString(l + 115, yc - 15, data["elec_ref"])
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 8); c.drawString(l + 8, rry - 13, "Rupees in words :")
    c.setFillColor(DARK); c.setFont("Helvetica-Bold", 8.2)
    wt = num_to_words(data["grand_total"])
    if len(wt) > 48:
        c.drawString(l + 8, rry - 27, wt[:48]); c.drawString(l + 8, rry - 39, wt[48:])
    else:
        c.drawString(l + 8, rry - 27, wt)
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 8); c.drawString(l + 8, rwy - 14, "Bank Details :")
    c.setFont("Helvetica-Bold", 8.5); c.drawString(l + 72, rwy - 14, "STATE BANK OF INDIA")
    c.setFont("Helvetica", 8); c.drawString(l + 72, rwy - 26, "Foundry Nagar, Agra")
    c.setFont("Helvetica-Bold", 8); c.drawString(l + 8, rwy - 40, "A/c. No. 10197087084   IFSC : SBIN0005717")

    trows = [
        ("Total Value of Supply of Goods Before GST", f"{data['subtotal']:,.2f}", False),
        (f"SGST @ {data['sgst_rate']:g}%", f"{data['sgst_amt']:,.2f}", False),
        (f"CGST @ {data['cgst_rate']:g}%", f"{data['cgst_amt']:,.2f}", False),
        (f"IGST @ {data['igst_rate']:g}%", f"{data['igst_amt']:,.2f}", False),
        ("Tax Payable on Reverse Charge if Any", data["reverse_charge"], False),
        ("Other Charges if Any", f"{data['other_charges']:,.2f}", False),
        ("Grand Total of Invoice", f"{data['grand_total']:,.2f}", True),
    ]
    rs = sh / len(trows)
    c.line(ca, yc, ca, yc - sh)
    for i, (lbl, vs, bold) in enumerate(trows):
        rt, rb = yc - i * rs, yc - (i + 1) * rs
        if i > 0:
            c.line(sx, rt, r, rt)
        if bold:
            c.setFillColor(BG)
            c.rect(sx, rb, r - sx, rs, fill=1, stroke=1)
            c.line(ca, rt, ca, rb)
        c.setFillColor(NAVY)
        c.setFont("Helvetica-Bold", 8.2 if bold else 7.6)
        c.drawString(sx + 6, rb + 5.5, lbl)
        c.setFillColor(DARK)
        c.setFont("Helvetica-Bold" if bold else "Helvetica", 8.5 if bold else 8.2)
        c.drawRightString(r - 6, rb + 5.5, vs)

    yc -= sh
    c.rect(l, b, bw, yc - b)
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(l + 8, yc - 14, "E.&O.E.")
    c.setFont("Helvetica", 7.8)
    c.drawString(l + 8, yc - 26, "Goods once sold will not be taken back or exchanged.")
    c.drawString(l + 8, yc - 37, "Subject to Agra Jurisdiction only.")
    c.setFillColor(RED)
    c.setFont("Helvetica-Bold", 9)
    c.drawRightString(r - 10, yc - 15, "For SHYAMJEE REFRIGERATION")
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawRightString(r - 10, b + 10, "Auth. Signatory")
    c.showPage()
    c.save()
    buf.seek(0)
    return buf

st.set_page_config(page_title="Shyamjee Refrigeration - Tax Invoice", layout="wide")
if "db" not in st.session_state:
    st.session_state.db = load_db()
for k, v in [("bill_gstin", ""), ("bill_name", ""), ("bill_address", ""), ("bill_state", "Uttar Pradesh"), ("bill_state_code", "09"), ("last_gst", "")]:
    if k not in st.session_state:
        st.session_state[k] = v

with st.sidebar:
    st.header("Saved Parties & HSN Memory")
    st.caption(f"Parties: {len(st.session_state.db['parties'])} | HSN Items: {len(st.session_state.db['hsn_map'])}")
    st.download_button("Download Memory Backup", data=json.dumps(st.session_state.db, indent=2), file_name="shyamjee_backup.json", mime="application/json")
    up = st.file_uploader("Restore Memory Backup", type=["json"])
    if up:
        try:
            res = json.load(up)
            if "parties" in res and "hsn_map" in res:
                st.session_state.db = res
                save_db(res)
                st.success("Restored!")
        except Exception:
            st.error("Invalid file.")

st.title("Shyamjee Refrigeration — Digital Tax Invoice")
with st.expander("1. Invoice & Transport Details", expanded=True):
    c1, c2, c3 = st.columns(3)
    invoice_no = c1.text_input("Invoice No. (Enter manually or leave blank)", value="", placeholder="e.g., 116")
    invoice_date = c1.text_input("Invoice Date", value=date.today().strftime("%d-%m-%Y"))
    transport_name = c2.text_input("Transport Name", value="")
    vehicle_no = c2.text_input("Vehicle No.", value="")
    gr_no = c3.text_input("G.R. No.", value="")
    transport_date = c3.text_input("Transport Date", value="")

with st.expander("2. Purchaser & Delivery Details", expanded=True):
    col_b, col_s = st.columns(2)
    with col_b:
        st.subheader("Details of Recipient (Purchaser)")
        parties = st.session_state.db["parties"]
        if parties:
            opts = ["-- Select Saved Party or Enter GSTIN Below --"] + [f"{v.get('name', 'Party')} ({g})" for g, v in parties.items()]
            sel = st.selectbox("Quick Fill from Saved Parties", opts)
            if sel != opts[0]:
                sg = sel.split("(")[-1].replace(")", "").strip()
                if sg in parties and st.session_state.last_gst != f"S_{sg}":
                    p = parties[sg]
                    st.session_state.bill_gstin, st.session_state.bill_name, st.session_state.bill_address = sg, p.get("name", ""), p.get("address", "")
                    st.session_state.bill_state, st.session_state.bill_state_code = p.get("state", "Uttar Pradesh"), p.get("state_code", sg[:2])
                    st.session_state.last_gst = f"S_{sg}"
                    st.rerun()
        g1, g2 = st.columns([3, 1])
        gst_in = g1.text_input("Purchaser GSTIN/UIN (Auto-fills Name, Address & State)", key="bill_gstin", placeholder="Enter 15-digit GSTIN").strip().upper()
        if len(gst_in) == 15 and (gst_in != st.session_state.last_gst or g2.button("Fetch GST", use_container_width=True)):
            st.session_state.last_gst = gst_in
            if gst_in[:2] in GST_STATES:
                st.session_state.bill_state_code, st.session_state.bill_state = gst_in[:2], GST_STATES[gst_in[:2]]
            if gst_in in parties:
                st.session_state.bill_name, st.session_state.bill_address = parties[gst_in].get("name", ""), parties[gst_in].get("address", "")
                st.rerun()
            fetched = fetch_gstin(gst_in)
            if fetched:
                st.session_state.bill_name, st.session_state.bill_address = fetched["name"], fetched["address"]
                st.session_state.db["parties"][gst_in] = {"name": fetched["name"], "address": fetched["address"], "state": st.session_state.bill_state, "state_code": st.session_state.bill_state_code}
                save_db(st.session_state.db)
                st.rerun()
            else:
                st.info("State auto-filled. Type Name & Address once—it will auto-save for next time.")
        bill_name = st.text_input("Purchaser Name", key="bill_name")
        bill_address = st.text_input("Purchaser Address", key="bill_address")
        b1, b2 = st.columns(2)
        bill_state = b1.text_input("Purchaser State", key="bill_state")
        bill_state_code = b2.text_input("Purchaser State Code", key="bill_state_code")
        if len(gst_in) == 15 and bill_name.strip():
            ex = parties.get(gst_in, {})
            if ex.get("name") != bill_name.strip() or ex.get("address") != bill_address.strip():
                st.session_state.db["parties"][gst_in] = {"name": bill_name.strip(), "address": bill_address.strip(), "state": bill_state.strip(), "state_code": bill_state_code.strip()}
                save_db(st.session_state.db)

    with col_s:
        st.subheader("Delivery Place of Supply of Goods")
        if st.checkbox("Same as Purchaser Details", value=True):
            ship_name, ship_address, ship_state, ship_state_code, ship_gstin = bill_name, bill_address, bill_state, bill_state_code, gst_in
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
        st.session_state.inv_items = [{"desc": "", "hsn": "", "qty": 1.0, "rate": 0.0, "ld": ""}]
    hmap = st.session_state.db["hsn_map"]
    for i, it in enumerate(st.session_state.inv_items):
        ic1, ic2, ic3, ic4, ic5 = st.columns([4, 1.5, 1.2, 1.5, 0.6])
        nd = ic1.text_input(f"Description #{i+1}", value=it["desc"], key=f"desc_{i}")
        ck = nd.strip().lower()
        if ck and ck != it.get("ld", ""):
            it["ld"] = ck
            if ck in hmap:
                it["hsn"] = hmap[ck]
                st.session_state[f"hsn_{i}"] = hmap[ck]
        nh = ic2.text_input("HSN Code", value=it["hsn"], key=f"hsn_{i}")
        if ck and nh.strip() and hmap.get(ck) != nh.strip():
            st.session_state.db["hsn_map"][ck] = nh.strip()
            save_db(st.session_state.db)
        it["desc"], it["hsn"] = nd, nh
        it["qty"] = ic3.number_input("Qty.", min_value=0.0, value=float(it["qty"]), step=1.0, key=f"qty_{i}")
        it["rate"] = ic4.number_input("Rate", min_value=0.0, value=float(it["rate"]), step=10.0, key=f"rate_{i}")
        if ic5.button("X", key=f"del_{i}") and len(st.session_state.inv_items) > 1:
            st.session_state.inv_items.pop(i)
            st.rerun()
    if st.button("+ Add Another Item"):
        st.session_state.inv_items.append({"desc": "", "hsn": "", "qty": 1.0, "rate": 0.0, "ld": ""})
        st.rerun()

with st.expander("4. Taxes & Other Charges", expanded=True):
    t1, t2, t3, t4, t5 = st.columns(5)
    intra = (bill_state_code.strip() in ("09", ""))
    sgst_rate = t1.number_input("SGST (%)", min_value=0.0, max_value=50.0, value=9.0 if intra else 0.0, step=0.5)
    cgst_rate = t2.number_input("CGST (%)", min_value=0.0, max_value=50.0, value=9.0 if intra else 0.0, step=0.5)
    igst_rate = t3.number_input("IGST (%)", min_value=0.0, max_value=50.0, value=0.0 if intra else 18.0, step=0.5)
    other_charges = t4.number_input("Other Charges (Rs.)", min_value=0.0, value=0.0, step=10.0)
    reverse_charge = t5.selectbox("Reverse Charge", ["No", "Yes"])
    elec_ref = st.text_input("Electronics Reference No. (IRN / Ack No.)", value="")

valid_items, subtotal = [], 0.0
for it in st.session_state.inv_items:
    if it["desc"].strip() or it["rate"] > 0:
        amt = round(it["qty"] * it["rate"], 2)
        subtotal += amt
        valid_items.append({**it, "amount": amt})

sgst_amt, cgst_amt, igst_amt = round(subtotal * sgst_rate / 100, 2), round(subtotal * cgst_rate / 100, 2), round(subtotal * igst_rate / 100, 2)
grand_total = round(subtotal + sgst_amt + cgst_amt + igst_amt + other_charges, 2)

st.divider()
m1, m2, m3 = st.columns(3)
m1.metric("Taxable Value", f"Rs. {subtotal:,.2f}")
m2.metric("Total GST", f"Rs. {(sgst_amt + cgst_amt + igst_amt):,.2f}")
m3.metric("Grand Total", f"Rs. {grand_total:,.2f}")

pdf_bytes = generate_pdf({
    "invoice_no": invoice_no, "invoice_date": invoice_date, "transport_name": transport_name, "vehicle_no": vehicle_no,
    "gr_no": gr_no, "transport_date": transport_date, "bill_name": bill_name, "bill_address": bill_address,
    "bill_state": bill_state, "bill_state_code": bill_state_code, "bill_gstin": gst_in, "ship_name": ship_name,
    "ship_address": ship_address, "ship_state": ship_state, "ship_state_code": ship_state_code, "ship_gstin": ship_gstin,
    "items": valid_items, "elec_ref": elec_ref, "subtotal": subtotal, "sgst_rate": sgst_rate, "sgst_amt": sgst_amt,
    "cgst_rate": cgst_rate, "cgst_amt": cgst_amt, "igst_rate": igst_rate, "igst_amt": igst_amt,
    "reverse_charge": reverse_charge, "other_charges": other_charges, "grand_total": grand_total,
})
st.download_button("Download Tax Invoice PDF", data=pdf_bytes, file_name=f"Tax_Invoice_{invoice_no.strip() or 'Blank'}.pdf", mime="application/pdf", type="primary")
