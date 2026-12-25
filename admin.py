import streamlit as st
import streamlit.components.v1 as components
import json
import os
import base64
import pandas as pd
from datetime import datetime
import random

st.set_page_config(page_title="RVS Admin Dashboard", page_icon="🛠️", layout="wide")

ORDERS_FILE = "orders_data.json"
SETTINGS_FILE = "settings_data.json"
STOCK_FILE = "stock_data.json"

BIBLE_VERSES = [
    '"నీ చేతుల పనులన్నిటిలోను నీ దేవుడైన యెహోవా నిన్ను ఆశీర్వదించును; నీ దేవుడైన యెహోవా నీకు తోడైయున్నాడు, నీకేమియు తక్కువకాదు." - ద్వితీయోపదేశకాండము 2:7',
    '"యెహోవా నీకు తోడైయుండి నీవు వెళ్లు ప్రతి మార్గమున నిన్ను కాపాడును." - ఆదికాండము 28:15',
    '"నీ మార్గములన్నిటియందు ఆయనను ఒప్పుకొనుము, అప్పుడు ఆయన నీ త్రోవలను సరాళము చేయును." - సామెతలు 3:6',
    '"యెహోవా నిన్ను ఆశీర్వదించి నిన్ను కాపాడును గాక; యెహోవా నీకు తన సన్నిధిని ప్రకాశింపజేసి నిన్ను కరుణించును గాక." - సంఖ్యాకాండము 6:24-25',
    '"నన్ను బలపరచువానియందే నేను సమస్తమును చేయగలను." - ఫిలిప్పీయులకు 4:13',
    '"మీరు చేయు ప్రతి పనిని మనుష్యుల నిమిత్తము కాక ప్రభువు నిమిత్తమని మనస్ఫూర్తిగా చేయుడి." - కొలొస్సయులకు 3:23',
    '"యెహోవా ఉత్తముడని రుచి చూచి తెలిసికొనుడి; ఆయనను ఆశ్రయించు నరుడు ధన్యుడు." - కీర్తనలు 34:8',
    '"నీవు నడుచు మార్గములో నీకు క్షేమము కలుగునట్లు నీ దేవుడైన యెహోవా నీకు ఉపదేశము చేయును." - యెషయా 48:17',
    '"భయపడకుము నేను నీకు తోడైయున్నాను, దిగులుపడకుము నేను నీ దేవుడనై యున్నాను." - యెషయా 41:10',
    '"సమాధానకరమైన దేవుడు మిమ్మును సంపూర్ణముగా పరిశుద్ధపరచును గాక." - 1 థెస్సలొనీకయులకు 5:23'
]

if "admin_verse" not in st.session_state:
    st.session_state.admin_verse = random.choice(BIBLE_VERSES)

DEFAULT_PRICES = {
    "B/W Print": 2.0,
    "Color Print": 10.0,
    "ID Card Xerox (B/W)": 10.0,
    "ID Card Original Print (Color)": 20.0,
    "Passport Size Photos": 50.0,
    "Lamination / Spiral Binding": 30.0
}

def get_logo_base64():
    if os.path.exists("logo.png"):
        with open("logo.png", "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    return ""

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "prices" not in data or not data["prices"]:
                data["prices"] = DEFAULT_PRICES
                save_settings(data)
            return data
    default_data = {
        "prices": DEFAULT_PRICES,
        "upi_id": "9133665887@ybl",
        "admin_pass": "rvs123"
    }
    save_settings(default_data)
    return default_data

def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=4)

def load_orders():
    if os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_orders(orders):
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=4)

def load_stock():
    if os.path.exists(STOCK_FILE):
        with open(STOCK_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    default_stock = [
        {"item": "A4 Paper Sheets", "qty": 500.0, "unit": "Sheets", "min_alert": 100.0},
        {"item": "Black Ink (PG-47 - 15ml/400p)", "qty": 15.0, "unit": "ml", "min_alert": 3.0},
        {"item": "Color Ink (CL-57 - 8ml/150p)", "qty": 8.0, "unit": "ml", "min_alert": 2.0},
        {"item": "Lamination Pouches (A4 / ID)", "qty": 100.0, "unit": "Pieces", "min_alert": 20.0},
        {"item": "Glossy Photo Paper (4x6)", "qty": 50.0, "unit": "Sheets", "min_alert": 10.0}
    ]
    save_stock(default_stock)
    return default_stock

def save_stock(stock_list):
    with open(STOCK_FILE, "w", encoding="utf-8") as f:
        json.dump(stock_list, f, ensure_ascii=False, indent=4)

def deduct_stock_for_order(order):
    if order.get("stock_deducted", False):
        return
    stock = load_stock()
    copies = float(order.get("copies", 1))
    srv = order.get("service", "")

    for s in stock:
        if "A4 Paper" in s["item"] and ("Print" in srv or "ID Card" in srv):
            s["qty"] = max(0.0, round(s["qty"] - copies, 2))
        elif "Black Ink" in s["item"] and ("B/W" in srv or "Xerox" in srv):
            s["qty"] = max(0.0, round(s["qty"] - (copies * 0.0375), 3))
        elif "Color Ink" in s["item"] and ("Color" in srv or "Original" in srv or "Photo" in srv):
            s["qty"] = max(0.0, round(s["qty"] - (copies * 0.0533), 3))
        elif "Lamination" in s["item"] and "Lamination" in srv:
            s["qty"] = max(0.0, round(s["qty"] - copies, 2))
        elif "Photo Paper" in s["item"] and "Photo" in srv:
            s["qty"] = max(0.0, round(s["qty"] - copies, 2))

    save_stock(stock)

@st.dialog("📄 ఆర్డర్ డాక్యుమెంట్ ప్రివ్యూ (Order Preview)", width="large")
def show_order_preview_popup(order_idx):
    orders = load_orders()
    if order_idx >= len(orders):
        st.error("ఆర్డర్ కనుగొనబడలేదు.")
        return

    order = orders[order_idx]
    st.markdown(f"### 🆔 {order['id']} — {order['name']} ({order['phone']})")
    st.info(f"**సర్వీస్:** {order['service']} | **కాపీలు:** {order['copies']} | **బిల్లు:** ₹{order['total']} | **పేమెంట్:** {order['payment_mode']} | **ప్రస్తుత స్థితి:** {order['status']}")

    col_r1, col_r2 = st.columns([1.5, 1])
    with col_r1:
        if order["status"] == "Ready to Print 🖨️":
            st.success("✅ **Ready to Print** — ప్రింట్ చేయడానికి సిద్ధంగా ఉంది!")
        else:
            if st.button("✅ Ready to Print గా మార్చండి", type="primary", use_container_width=True):
                orders[order_idx]["status"] = "Ready to Print 🖨️"
                save_orders(orders)
                st.rerun()
    with col_r2:
        if st.button("🎉 Completed (స్టాక్ అప్‌డేట్)", use_container_width=True):
            deduct_stock_for_order(order)
            orders[order_idx]["status"] = "Completed ✅"
            orders[order_idx]["stock_deducted"] = True
            save_orders(orders)
            st.rerun()

    if os.path.exists(order["file_path"]):
        with open(order["file_path"], "rb") as f:
            file_bytes = f.read()
        
        b64_data = base64.b64encode(file_bytes).decode("utf-8")
        safe_id = order["id"].replace("-", "_")

        if "pdf" in order["file_type"].lower():
            html_code = f"""
            <div style="font-family: sans-serif; border: 1px solid #cbd5e1; border-radius: 10px; padding: 10px; background: #f8fafc;">
                <button onclick="printPdf_{safe_id}()" style="
                    background-color: #16a34a; color: white; border: none; padding: 10px 20px;
                    border-radius: 8px; font-size: 15px; font-weight: bold; cursor: pointer; margin-bottom: 10px; width: 100%;">
                    🖨️ Direct Print (డౌన్‌లోడ్ లేకుండా ప్రింట్ చేయండి)
                </button>
                <iframe id="pdfFrame_{safe_id}" src="data:application/pdf;base64,{b64_data}" width="100%" height="380px" style="border:1px solid #94a3b8; border-radius:6px;"></iframe>
            </div>
            <script>
                function printPdf_{safe_id}() {{
                    var frm = document.getElementById("pdfFrame_{safe_id}").contentWindow;
                    frm.focus();
                    frm.print();
                }}
            </script>
            """
        else:
            html_code = f"""
            <div style="font-family: sans-serif; border: 1px solid #cbd5e1; border-radius: 10px; padding: 10px; background: #f8fafc;">
                <button onclick="printImg_{safe_id}()" style="
                    background-color: #16a34a; color: white; border: none; padding: 10px 20px;
                    border-radius: 8px; font-size: 15px; font-weight: bold; cursor: pointer; margin-bottom: 10px; width: 100%;">
                    🖨️ Direct Print (డౌన్‌లోడ్ లేకుండా ప్రింట్ చేయండి)
                </button>
                <div style="text-align:center; background:white; padding:10px; border-radius:6px; border:1px solid #94a3b8;">
                    <img src="data:{order['file_type']};base64,{b64_data}" style="max-height:360px; max-width:100%; object-fit:contain;" />
                </div>
            </div>
            <script>
                function printImg_{safe_id}() {{
                    var win = window.open('', '_blank', 'width=800,height=600');
                    win.document.write('<html><head><title>Print</title><style>@page{{margin:0;}} body{{margin:0; text-align:center;}} img{{width:100%; height:auto;}}</style></head><body>');
                    win.document.write('<img src="data:{order['file_type']};base64,{b64_data}" onload="window.print(); window.close();" />');
                    win.document.write('</body></html>');
                    win.document.close();
                }}
            </script>
            """
        components.html(html_code, height=460)
    else:
        st.warning("ఫైల్ కనుగొనబడలేదు.")

st.markdown("""
<style>
    .verse-banner {
        background: linear-gradient(90deg, #2c1e4a, #3b1c54);
        color: #ffd54f; text-align: center; padding: 11px 16px;
        border-radius: 8px; font-weight: bold; margin-bottom: 16px;
        font-size: 14.5px;
    }
    .admin-header-box {
        background-color: #ffffff;
        padding: 16px 25px;
        border-radius: 14px;
        border-bottom: 4px solid #1a237e;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        margin-bottom: 18px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-wrap: wrap;
        gap: 18px;
    }
    .admin-logo-img {
        width: 95px;
        height: auto;
        border-radius: 12px;
        box-shadow: 0 3px 10px rgba(0,0,0,0.12);
    }
    .shop-title { color: #1a237e; font-size: 30px; font-weight: 800; margin: 0; line-height: 1.2; }
    .shop-sub { color: #0d47a1; font-size: 16px; font-weight: 700; margin-top: 4px; }
</style>
""", unsafe_allow_html=True)

st.markdown(f"""
<div class="verse-banner">
    {st.session_state.admin_verse}
</div>
""", unsafe_allow_html=True)

logo_b64 = get_logo_base64()
logo_html = f'<img src="data:image/png;base64,{logo_b64}" class="admin-logo-img" alt="RVS Logo">' if logo_b64 else ''

st.markdown(f"""
<div class="admin-header-box">
    <div>{logo_html}</div>
    <div>
        <div class="shop-title">RVS జిరాక్స్ & ప్రింట్స్</div>
        <div class="shop-sub">— Admin Dashboard & Shop Management —</div>
    </div>
</div>
""", unsafe_allow_html=True)

settings = load_settings()

if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False

if not st.session_state.admin_logged_in:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<h3 style='text-align:center; color:#1a237e;'>🔐 RVS Admin Login</h3>", unsafe_allow_html=True)
        with st.container(border=True):
            pwd = st.text_input("Admin Password ఎంటర్ చేయండి:", type="password")
            if st.button("Login", type="primary", use_container_width=True):
                if pwd == settings["admin_pass"]:
                    st.session_state.admin_logged_in = True
                    st.rerun()
                else:
                    st.error("తప్పు పాస్‌వర్డ్!")
    st.stop()

_, b_col1, b_col2 = st.columns([4, 1, 1])
with b_col1:
    if st.button("🔄 Refresh & కొత్త వాక్యం", use_container_width=True):
        st.session_state.admin_verse = random.choice(BIBLE_VERSES)
        st.rerun()
with b_col2:
    if st.button("🚪 Logout", type="primary", use_container_width=True):
        st.session_state.admin_logged_in = False
        st.rerun()

orders = load_orders()
stock_items = load_stock()

total_revenue = sum(o["total"] for o in orders)
pending_count = sum(1 for o in orders if "Pending" in o["status"])
low_stock_count = sum(1 for s in stock_items if s["qty"] <= s["min_alert"])

m1, m2, m3, m4 = st.columns(4)
m1.metric("📦 మొత్తం ఆర్డర్లు", len(orders))
m2.metric("⏳ పెండింగ్ ఆర్డర్లు", pending_count)
m3.metric("💰 మొత్తం ఆదాయం", f"₹{total_revenue:.2f}")
m4.metric("⚠️ Low Stock అలర్ట్స్", f"{low_stock_count} Items")

st.divider()

tab1, tab2, tab3, tab4 = st.tabs([
    "📋 కస్టమర్ ఆర్డర్లు (Orders)",
    "📦 స్టాక్ & ఇన్వెంటరీ (Stock)",
    "📊 రిపోర్ట్స్ & డౌన్‌లోడ్ (Reports)",
    "⚙️ రేట్లు & సెట్టింగ్స్ (Settings)"
])

# ==================== TAB 1: ORDERS ====================
with tab1:
    if not orders:
        st.info("ఇంకా ఎలాంటి ఆర్డర్లు రాలేదు.")
    else:
        st.caption("💡 ఏదైనా **Order ID** బటన్ మీద క్లిక్ చేస్తే డాక్యుమెంట్ Preview Popup & Direct Print ఓపెన్ అవుతుంది.")
        hc1, hc2, hc3, hc4, hc5, hc6, hc7 = st.columns([1.2, 1.5, 1.8, 0.8, 1, 1.5, 0.6])
        hc1.markdown("**Order ID (క్లిక్)**")
        hc2.markdown("**కస్టమర్ & ఫోన్**")
        hc3.markdown("**సర్వీస్**")
        hc4.markdown("**కాపీలు**")
        hc5.markdown("**బిల్లు & పేమెంట్**")
        hc6.markdown("**స్టేటస్**")
        hc7.markdown("**Delete**")
        st.markdown("<hr style='margin:5px 0;'>", unsafe_allow_html=True)

        for idx, order in enumerate(reversed(orders)):
            real_idx = len(orders) - 1 - idx
            r1, r2, r3, r4, r5, r6, r7 = st.columns([1.2, 1.5, 1.8, 0.8, 1, 1.5, 0.6])
            
            with r1:
                if st.button(f"👁️ {order['id']}", key=f"btn_{order['id']}", use_container_width=True):
                    show_order_preview_popup(real_idx)
            with r2:
                st.write(f"**{order['name']}**\n\n📞 {order['phone']}")
            with r3:
                st.write(f"{order['service']}\n\n🕒 {order['time']}")
            with r4:
                st.write(f"{order['copies']}")
            with r5:
                pay_short = "UPI" if "Online" in order["payment_mode"] else "Cash"
                st.write(f"**₹{order['total']}** ({pay_short})")
            with r6:
                st.write(f"**{order['status']}**")
            with r7:
                if st.button("🗑️", key=f"del_{order['id']}"):
                    if os.path.exists(order["file_path"]):
                        os.remove(order["file_path"])
                    orders.pop(real_idx)
                    save_orders(orders)
                    st.rerun()
            st.markdown("<hr style='margin:4px 0; border-top: 1px dashed #e2e8f0;'>", unsafe_allow_html=True)

# ==================== TAB 2: STOCK & INVENTORY ====================
with tab2:
    st.subheader("📦 షాప్ స్టాక్ & ఇన్వెంటరీ వివరాలు")
    st.caption("ℹ️ ఆర్డర్ 'Completed' అయినప్పుడు A4 పేపర్లు మరియు Black/Color ఇంక్ ఆటోమేటిక్‌గా తగ్గుతాయి.")

    for i, item in enumerate(stock_items):
        is_low = item["qty"] <= item["min_alert"]
        with st.container(border=True):
            sc1, sc2, sc3, sc4 = st.columns([2.5, 1.5, 1.5, 1])
            with sc1:
                if is_low:
                    st.error(f"⚠️ **{item['item']}** — తక్కువ స్టాక్! (ప్రస్తుతం: **{item['qty']} {item['unit']}**)")
                else:
                    st.success(f"✅ **{item['item']}** — అందుబాటులో ఉంది: **{item['qty']} {item['unit']}**")
            with sc2:
                add_qty = st.number_input(f"కొత్త స్టాక్ కలుపు ({item['unit']}):", min_value=0.0, step=1.0, key=f"add_{i}")
            with sc3:
                if st.button(f"➕ Add Stock", key=f"btn_add_{i}", use_container_width=True):
                    if add_qty > 0:
                        stock_items[i]["qty"] = round(stock_items[i]["qty"] + add_qty, 3)
                        save_stock(stock_items)
                        st.rerun()
            with sc4:
                if st.button("🗑️ తొలగించు", key=f"del_stk_{i}", use_container_width=True):
                    stock_items.pop(i)
                    save_stock(stock_items)
                    st.rerun()

    st.divider()
    st.subheader("➕ కొత్త స్టాక్ ఐటమ్ యాడ్ చేయండి")
    with st.container(border=True):
        nc1, nc2, nc3, nc4 = st.columns([2.5, 1.2, 1.2, 1.2])
        with nc1:
            new_item_name = st.text_input("ఐటమ్ పేరు (ఉదా: Spiral Coils, Airtel SIMs)")
        with nc2:
            new_item_qty = st.number_input("ప్రస్తుత పరిమాణం (Qty):", min_value=0.0, value=50.0, step=1.0)
        with nc3:
            new_item_unit = st.selectbox("యూనిట్ (Unit):", ["Sheets", "ml", "Pieces", "Packets", "Boxes", "Cards"])
        with nc4:
            new_item_alert = st.number_input("Min Alert (హెచ్చరిక):", min_value=1.0, value=10.0, step=1.0)
        
        if st.button("💾 కొత్త స్టాక్ ఐటమ్ సేవ్ చేయండి", type="primary"):
            if new_item_name.strip():
                stock_items.append({
                    "item": new_item_name.strip(),
                    "qty": new_item_qty,
                    "unit": new_item_unit,
                    "min_alert": new_item_alert
                })
                save_stock(stock_items)
                st.success(f"'{new_item_name}' స్టాక్ లిస్ట్‌లో యాడ్ అయింది!")
                st.rerun()
            else:
                st.warning("దయచేసి ఐటమ్ పేరు ఎంటర్ చేయండి.")

# ==================== TAB 3: REPORTS & DOWNLOADS ====================
with tab3:
    st.subheader("📊 సేల్స్, ఆదాయం & స్టాక్ రిపోర్ట్స్ (Report Downloads)")

    if orders:
        df_orders = pd.DataFrame(orders)
        report_cols = [c for c in ["id", "time", "name", "phone", "service", "copies", "total", "payment_mode", "status"] if c in df_orders.columns]
        df_clean = df_orders[report_cols].copy()
        df_clean.columns = ["Order ID", "Time", "Customer Name", "Phone", "Service", "Copies", "Amount (₹)", "Payment Mode", "Status"][:len(report_cols)]

        upi_rev = sum(o["total"] for o in orders if "Online" in o["payment_mode"])
        cash_rev = sum(o["total"] for o in orders if "Cash" in o["payment_mode"])

        rc1, rc2, rc3 = st.columns(3)
        rc1.metric("💳 Online (UPI) ఆదాయం", f"₹{upi_rev:.2f}")
        rc2.metric("💵 Cash ఆదాయం", f"₹{cash_rev:.2f}")
        rc3.metric("📈 మొత్తం ఆదాయం", f"₹{(upi_rev + cash_rev):.2f}")

        status_filter = st.selectbox("రిపోర్ట్ ఫిల్టర్ (Filter by Status):", ["All Orders", "Completed ✅", "Pending ⏳", "Ready to Print 🖨️"])
        if status_filter != "All Orders":
            df_filtered = df_clean[df_clean["Status"] == status_filter]
        else:
            df_filtered = df_clean

        st.dataframe(df_filtered, use_container_width=True, hide_index=True)

        dl1, dl2 = st.columns(2)
        with dl1:
            csv_orders = df_filtered.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label="📥 కస్టమర్ ఆర్డర్స్ & ఆదాయం రిపోర్ట్ డౌన్‌లోడ్ (CSV / Excel)",
                data=csv_orders,
                file_name=f"RVS_Orders_Report_{datetime.now().strftime('%Y_%m_%d')}.csv",
                mime="text/csv",
                type="primary",
                use_container_width=True
            )
        with dl2:
            df_stock = pd.DataFrame(stock_items)
            df_stock.columns = ["Item Name", "Available Qty", "Unit", "Min Alert Level"]
            csv_stock = df_stock.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label="📥 స్టాక్ & ఇన్వెంటరీ రిపోర్ట్ డౌన్‌లోడ్ (CSV / Excel)",
                data=csv_stock,
                file_name=f"RVS_Stock_Report_{datetime.now().strftime('%Y_%m_%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
    else:
        st.info("రిపోర్ట్స్ జనరేట్ చేయడానికి ఇంకా ఆర్డర్లు లేవు. స్టాక్ రిపోర్ట్ మాత్రం కింద డౌన్‌లోడ్ చేసుకోవచ్చు:")
        df_stock = pd.DataFrame(stock_items)
        df_stock.columns = ["Item Name", "Available Qty", "Unit", "Min Alert Level"]
        st.dataframe(df_stock, use_container_width=True, hide_index=True)
        st.download_button(
            label="📥 స్టాక్ రిపోర్ట్ డౌన్‌లోడ్ (CSV / Excel)",
            data=df_stock.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"RVS_Stock_Report_{datetime.now().strftime('%Y_%m_%d')}.csv",
            mime="text/csv",
            type="primary"
        )

# ==================== TAB 4: SETTINGS (FULL PRICE & SERVICE CONTROL) ====================
with tab4:
    st.subheader("💲 సర్వీస్ రేట్లు మార్చండి (Update Service Prices)")
    st.caption("ℹ️ ఇక్కడ మీరు మార్చిన రేట్లు వెంటనే కస్టమర్ బిల్లింగ్ మరియు Dynamic QR కోడ్‌లో అప్‌డేట్ అవుతాయి.")

    with st.container(border=True):
        updated_prices = {}
        srv_to_delete = None

        for idx, (srv, price) in enumerate(settings["prices"].items()):
            p_col1, p_col2, p_col3 = st.columns([2.5, 1.5, 0.7])
            with p_col1:
                st.markdown(f"**{srv}**")
            with p_col2:
                updated_prices[srv] = st.number_input(
                    f"రేటు (₹) - {srv}",
                    value=float(price),
                    min_value=1.0,
                    step=1.0,
                    label_visibility="collapsed",
                    key=f"price_inp_{idx}"
                )
            with p_col3:
                if st.button("🗑️", key=f"del_srv_{idx}", help="ఈ సర్వీస్ తొలగించండి"):
                    srv_to_delete = srv

        if srv_to_delete:
            del settings["prices"][srv_to_delete]
            save_settings(settings)
            st.warning(f"'{srv_to_delete}' తొలగించబడింది!")
            st.rerun()

        st.divider()
        st.subheader("🔐 UPI ID & Admin Password సెట్టింగ్స్")
        s_col1, s_col2 = st.columns(2)
        with s_col1:
            new_upi = st.text_input("Shop UPI ID (PhonePe / GPay):", value=settings["upi_id"])
        with s_col2:
            new_pass = st.text_input("Admin Password:", value=settings["admin_pass"], type="password")

        if st.button("💾 అన్ని రేట్లు & సెట్టింగ్స్ సేవ్ చేయండి", type="primary", use_container_width=True):
            settings["prices"] = updated_prices
            settings["upi_id"] = new_upi.strip()
            settings["admin_pass"] = new_pass
            save_settings(settings)
            st.success("✅ కొత్త రేట్లు, UPI ID మరియు సెట్టింగ్స్ విజయవంతంగా సేవ్ అయ్యాయి!")

    st.write("")
    # కొత్త సర్వీస్ & రేటు యాడ్ చేసుకునే ఆప్షన్
    st.subheader("➕ కొత్త సర్వీస్ & రేటు యాడ్ చేయండి (Add New Service)")
    with st.container(border=True):
        ns1, ns2, ns3 = st.columns([2.5, 1.5, 1])
        with ns1:
            new_srv_name = st.text_input("కొత్త సర్వీస్ పేరు (ఉదా: A3 Color Print, PVC Card Print)")
        with ns2:
            new_srv_rate = st.number_input("రేటు (₹):", min_value=1.0, value=10.0, step=1.0)
        with ns3:
            st.write("")
            if st.button("➕ Add Service", type="primary", use_container_width=True):
                if new_srv_name.strip():
                    settings["prices"][new_srv_name.strip()] = new_srv_rate
                    save_settings(settings)
                    st.success(f"'{new_srv_name}' (₹{new_srv_rate}) యాడ్ అయింది!")
                    st.rerun()
                else:
                    st.warning("సర్వీస్ పేరు ఎంటర్ చేయండి.")
