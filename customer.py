import streamlit as st
import qrcode
from PIL import Image, ImageChops, ImageOps, ImageDraw
from io import BytesIO
from datetime import datetime
import json
import os
import base64
import random

st.set_page_config(page_title="RVS జిరాక్స్ & ప్రింట్స్ ఆన్‌లైన్ ఆన్‌లైన్ సర్వీసెస్ ", page_icon="🖨️", layout="wide")

ORDERS_FILE = "orders_data.json"
SETTINGS_FILE = "settings_data.json"
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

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

if "current_verse" not in st.session_state:
    st.session_state.current_verse = random.choice(BIBLE_VERSES)

DEFAULT_PRICES = {
    "B/W Print": 2.0,
    "Color Print": 10.0,
    "ID Card Xerox (B/W)": 10.0,
    "ID Card Original Print (Color)": 20.0,
    "Passport Size Photos": 50.0,
    "Lamination / Spiral Binding": 30.0
}

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            updated = False
            for k, v in DEFAULT_PRICES.items():
                if k not in data.get("prices", {}):
                    data.setdefault("prices", {})[k] = v
                    updated = True
            if "ID Card (Front & Back)" in data.get("prices", {}):
                del data["prices"]["ID Card (Front & Back)"]
                updated = True
            if updated:
                with open(SETTINGS_FILE, "w", encoding="utf-8") as fw:
                    json.dump(data, fw, ensure_ascii=False, indent=4)
            return data

    default_settings = {
        "prices": DEFAULT_PRICES,
        "upi_id": "9133665887-3@ybl",
        "admin_pass": "rvs123"
    }
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(default_settings, f, ensure_ascii=False, indent=4)
    return default_settings

def load_orders():
    if os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_orders(orders):
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=4)

def auto_crop_card(img):
    img = ImageOps.exif_transpose(img).convert("RGB")
    bg = Image.new("RGB", img.size, img.getpixel((0, 0)))
    diff = ImageChops.difference(img, bg)
    diff = ImageChops.add(diff, diff, 2.0, -35)
    bbox = diff.getbbox()
    if bbox:
        x1 = max(0, bbox[0] - 4)
        y1 = max(0, bbox[1] - 4)
        x2 = min(img.width, bbox[2] + 4)
        y2 = min(img.height, bbox[3] + 4)
        return img.crop((x1, y1, x2, y2))
    return img

def merge_id_cards_to_a4_top(front_file, back_file, is_bw_xerox=False):
    a4_w, a4_h = 2480, 3508
    a4_canvas = Image.new("RGB", (a4_w, a4_h), "white")
    card_w, card_h = 1011, 638

    front_img = auto_crop_card(Image.open(front_file)).resize((card_w, card_h), Image.Resampling.LANCZOS)
    back_img = auto_crop_card(Image.open(back_file)).resize((card_w, card_h), Image.Resampling.LANCZOS)

    if is_bw_xerox:
        front_img = ImageOps.grayscale(front_img).convert("RGB")
        back_img = ImageOps.grayscale(back_img).convert("RGB")

    gap = 100
    total_cards_w = (card_w * 2) + gap
    start_x = (a4_w - total_cards_w) // 2
    top_y = 140

    a4_canvas.paste(front_img, (start_x, top_y))
    a4_canvas.paste(back_img, (start_x + card_w + gap, top_y))

    draw = ImageDraw.Draw(a4_canvas)
    draw.rectangle([start_x, top_y, start_x + card_w, top_y + card_h], outline="#94a3b8", width=3)
    draw.rectangle([start_x + card_w + gap, top_y, start_x + (card_w * 2) + gap, top_y + card_h], outline="#94a3b8", width=3)

    buf = BytesIO()
    a4_canvas.save(buf, format="JPEG", quality=95, dpi=(300, 300))
    return buf.getvalue()

settings = load_settings()

if "order_ready" not in st.session_state:
    st.session_state.order_ready = False

def reset_ready():
    st.session_state.order_ready = False

def generate_upi_qr_with_logo(upi_id, name, amount):
    upi_url = f"upi://pay?pa={upi_id}&pn={name}&am={amount:.2f}&cu=INR"
    qr = qrcode.QRCode(
        version=2,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=2
    )
    qr.add_data(upi_url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="#1a237e", back_color="white").convert("RGB")

    if os.path.exists("logo.png"):
        logo = Image.open("logo.png").convert("RGBA")
        qr_w, qr_h = qr_img.size
        logo_size = int(qr_w * 0.24)
        logo = logo.resize((logo_size, logo_size), Image.Resampling.LANCZOS)
        pos = ((qr_w - logo_size) // 2, (qr_h - logo_size) // 2)
        qr_img.paste(logo, pos, mask=logo)

    buf = BytesIO()
    qr_img.save(buf, format="PNG")
    return buf.getvalue()

def get_logo_base64():
    if os.path.exists("logo.png"):
        with open("logo.png", "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    return ""

st.markdown("""
<style>
    .verse-banner {
        background: linear-gradient(90deg, #2c1e4a, #3b1c54);
        color: #ffd54f; text-align: center; padding: 11px 16px;
        border-radius: 8px; font-weight: bold; margin-bottom: 16px;
        font-size: 14.5px;
    }
    .header-box {
        background-color: #ffffff;
        padding: 20px 28px;
        border-radius: 14px;
        border-bottom: 4px solid #1a237e;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        margin-bottom: 22px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-wrap: wrap;
        gap: 20px;
    }
    .header-logo-before { display: flex; align-items: center; justify-content: center; }
    .header-logo-img { width: 115px; height: auto; border-radius: 12px; box-shadow: 0 3px 10px rgba(0,0,0,0.12); }
    .header-details-after { text-align: left; }
    .shop-title { color: #1a237e; font-size: 32px; font-weight: 800; margin: 0; line-height: 1.2; }
    .shop-sub { color: #0d47a1; font-size: 18px; font-weight: 700; margin: 4px 0 10px 0; }
    .contact-pill { background: #1e293b; color: white; padding: 6px 18px; border-radius: 25px; display: inline-block; font-size: 14px; font-weight: 600; }
    .service-card { background: white; padding: 16px; border-radius: 12px; border-top: 4px solid #0d47a1; box-shadow: 0 2px 8px rgba(0,0,0,0.06); height: 100%; }
    
    /* Custom Scroll Box Styling for Our Services */
    .srv-scroll-item {
        background: #f8fafc;
        border-left: 4px solid #1a237e;
        padding: 10px 12px;
        border-radius: 8px;
        margin-bottom: 10px;
        font-size: 13.5px;
    }
    .srv-scroll-title {
        font-weight: 800;
        color: #1a237e;
        margin-bottom: 4px;
        font-size: 14.5px;
    }
</style>
""", unsafe_allow_html=True)

# 1. టాప్ బైబిల్ వాక్యం
st.markdown(f'<div class="verse-banner">{st.session_state.current_verse}</div>', unsafe_allow_html=True)

import urllib.parse

# --- 100% WORKING WHATSAPP LINK ---
sub = "a" + "p" + "i"
domain = "whatsapp" + ".com"
base_url = f"https://{sub}.{domain}/send"
phone_num = "918522868463"
msg_text = urllib.parse.quote("Namaste RVS Xerox & Prints! Naku help kavali.")
wa_link = f"{base_url}?phone={phone_num}&text={msg_text}"

st.markdown(f"""
<style>
.floating-wa {{
    position: fixed;
    bottom: 22px;
    right: 22px;
    background-color: #25D366;
    color: white !important;
    padding: 12px 20px;
    border-radius: 50px;
    font-size: 15px;
    font-weight: 700;
    text-decoration: none;
    box-shadow: 0 6px 18px rgba(37, 211, 102, 0.4);
    z-index: 9999;
    display: flex;
    align-items: center;
    gap: 8px;
}}
.floating-wa:hover {{
    background-color: #1EBE5D;
}}
</style>

<a href="{wa_link}" target="_blank" class="floating-wa">
    💬 WhatsApp సపోర్ట్
</a>
""", unsafe_allow_html=True)

# 2. హెడర్ బాక్స్
logo_b64 = get_logo_base64()
logo_html = f'<img src="data:image/png;base64,{logo_b64}" class="header-logo-img" alt="RVS Logo">' if logo_b64 else ''

st.markdown(f"""
<div class="header-box">
    <div class="header-logo-before">{logo_html}</div>
    <div class="header-details-after">
        <div class="shop-title">RVS జిరాక్స్ & ప్రింట్స్ ఆన్‌లైన్ సర్వీసెస్</div>
        <div class="shop-sub">  మీ డిజిటల్ మరియు ప్రింట్ కేంద్రం -- అన్ని ఆన్‌లైన్ సేవలు ఒకే చోట </div>
        <div class="contact-pill"> N. విక్టర్ పాల్       | 📞 8522868463 |           📍 జొన్నలగరువు, భీమవరం</div>
    </div>
</div>
""", unsafe_allow_html=True)

# 3. Quick Services Cards
st.subheader("⚡ త్వరిత సేవలు (Quick Services)")
qc1, qc2, qc3 = st.columns(3)
with qc1:
    st.markdown('<div class="service-card"><h4>🖨️ B/W & కలర్ ప్రింట్స్</h4><p>మీ PDF లేదా డాక్యుమెంట్లను అప్‌లోడ్ చేసి వేగంగా ప్రింట్ పొందండి.</p></div>', unsafe_allow_html=True)
with qc2:
    st.markdown('<div class="service-card"><h4>🪪 ID కార్డ్ Xerox & Original Print</h4><p>ఆధార్, పాన్, ఓటర్ కార్డ్ Front & Back ఆటోమేటిక్ క్రాప్ అయి ఒకే A4 పేజీ పైన సెట్ అవుతుంది.</p></div>', unsafe_allow_html=True)
with qc3:
    st.markdown('<div class="service-card"><h4>📸 పాస్‌పోర్ట్ సైజు ఫోటోలు</h4><p>అర్జెంట్ పాస్‌పోర్ట్ ఫోటోలు, లామినేషన్ & స్పైరల్ బైండింగ్.</p></div>', unsafe_allow_html=True)

st.divider()

col_order, col_right = st.columns([2, 1])

# ఎడమ కాలమ్: ఆర్డర్ & ఫైల్ అప్‌లోడ్
with col_order:
    st.subheader("📤 ఫైల్స్ అప్‌లోడ్ చేసి ఆర్డర్ చేయండి")
    with st.container(border=True):
        cust_name = st.text_input("కస్టమర్ పేరు (Customer Name) *", on_change=reset_ready)
        cust_phone = st.text_input("ఫోన్ నంబర్ (Phone Number) *", max_chars=10, on_change=reset_ready)
        
        service_list = list(settings["prices"].keys())
        selected_service = st.selectbox("సర్వీస్ రకం ఎంచుకోండి *", service_list, on_change=reset_ready)
        copies = st.number_input("పేజీలు / కాపీల సంఖ్య (Pages / Copies) *", min_value=1, max_value=500, value=1, on_change=reset_ready)

        is_id_card_mode = ("id card" in selected_service.lower())
        is_bw_xerox = ("xerox" in selected_service.lower())
        final_file_bytes = None
        final_file_name = ""
        final_file_type = ""

        if is_id_card_mode:
            mode_label = "ID Card Xerox (B/W)" if is_bw_xerox else "ID Card Original Print (Color)"
            st.info(f"🪪 **{mode_label}:** కింద Front Side మరియు Back Side ఫైల్స్ అప్‌లోడ్ చేయండి. రెండూ కలిసి ఒకే A4 పేజీలో ప్రివ్యూ కనిపిస్తాయి.")
            
            id_c1, id_c2 = st.columns(2)
            with id_c1:
                front_file = st.file_uploader("1️⃣ Front Side (ముందు వైపు ఫైల్) *", type=["jpg", "jpeg", "png"], key="id_front", on_change=reset_ready)
            with id_c2:
                back_file = st.file_uploader("2️⃣ Back Side (వెనుక వైపు ఫైల్) *", type=["jpg", "jpeg", "png"], key="id_back", on_change=reset_ready)

            if front_file is not None and back_file is not None:
                final_file_bytes = merge_id_cards_to_a4_top(front_file, back_file, is_bw_xerox=is_bw_xerox)
                prefix = "ID_Xerox_BW" if is_bw_xerox else "ID_Original_Color"
                final_file_name = f"{prefix}_{front_file.name.split('.')[0]}.jpg"
                final_file_type = "image/jpeg"

                st.success("✅ Front & Back ఒకే A4 పేజీపై సెట్ అయ్యాయి! కింద ప్రివ్యూ చెక్ చేసుకోండి:")
                st.image(final_file_bytes, caption=f"👁️ A4 Page Preview ({mode_label} - Top Merged)", width=380)
            elif front_file is not None or back_file is not None:
                st.warning("⏳ దయచేసి Front మరియు Back రెండు వైపుల ఫైల్స్ అప్‌లోడ్ చేస్తే ఒకే పేజీ ప్రివ్యూ వస్తుంది.")
        else:
            uploaded_file = st.file_uploader("ఫైల్ అప్‌లోడ్ చేయండి (PDF, JPG, PNG) *", type=["pdf", "jpg", "jpeg", "png"], on_change=reset_ready)
            if uploaded_file is not None:
                final_file_bytes = uploaded_file.getvalue()
                final_file_name = uploaded_file.name
                final_file_type = uploaded_file.type

                with st.expander(f"👁️ Document Preview: {uploaded_file.name} (క్లిక్ చేసి మీ ఫైల్ చెక్ చేసుకోండి)", expanded=True):
                    if "pdf" in uploaded_file.type.lower():
                        b64_pdf = base64.b64encode(final_file_bytes).decode("utf-8")
                        st.markdown(f'<iframe src="data:application/pdf;base64,{b64_pdf}" width="100%" height="380" style="border:1px solid #cbd5e1; border-radius:8px;"></iframe>', unsafe_allow_html=True)
                    else:
                        st.image(final_file_bytes, caption="అప్‌లోడ్ చేసిన డాక్యుమెంట్ ప్రివ్యూ", width=380)

        # STEP 1: Continue Order Button
        if not st.session_state.order_ready:
            if st.button("➡️ Continue Order (ఆర్డర్ కొనసాగించండి)", type="primary", use_container_width=True):
                if not cust_name.strip() or not cust_phone.strip() or final_file_bytes is None:
                    st.warning("దయచేసి మీ పేరు, ఫోన్ నంబర్ మరియు అవసరమైన ఫైల్(లు) తప్పనిసరిగా అప్‌లోడ్ చేయండి!")
                else:
                    st.session_state.order_ready = True
                    st.rerun()

        # STEP 2: Ready to Process & Conditional Payment QR
        if st.session_state.order_ready and final_file_bytes is not None:
            st.success("✅ **Ready to Process** — మీ ఆర్డర్ సిద్ధంగా ఉంది!")
            
            unit_price = settings["prices"][selected_service]
            total_bill = unit_price * copies
            st.markdown(f"### 💰 మొత్తం బిల్లు: **₹{total_bill:.2f}**")

            payment_mode = st.radio(
                "పేమెంట్ విధానం ఎంచుకోండి (Select Payment Mode):",
                ["Online Payment (UPI QR Scan)", "Cash at Counter (షాప్ వద్ద క్యాష్ ఇస్తాను)"],
                horizontal=True
            )

            if payment_mode == "Online Payment (UPI QR Scan)":
                qr_col1, qr_col2 = st.columns([1, 2])
                with qr_col1:
                    qr_bytes = generate_upi_qr_with_logo(settings["upi_id"], "RVS Xerox", total_bill)
                    st.image(qr_bytes, caption=f"Scan & Pay ₹{total_bill:.2f}", width=180)
                with qr_col2:
                    st.info(f"PhonePe / GPay / Paytm ద్వారా ఈ QR కోడ్ స్కాన్ చేస్తే ఆటోమేటిక్‌గా **₹{total_bill:.2f}** సెట్ అవుతుంది. పేమెంట్ పూర్తయ్యాక కింది Submit బటన్ నొక్కండి.")
            else:
                st.warning(f"💵 మీరు షాప్ కౌంటర్ వద్ద **₹{total_bill:.2f}** క్యాష్ చెల్లించాలి. ఆర్డర్ కన్ఫర్మ్ చేయడానికి కింది Submit బటన్ నొక్కండి.")

            if st.button("✅ ఆర్డర్ సబ్మిట్ చేయండి (Submit Order)", type="primary", use_container_width=True):
                orders = load_orders()
                order_id = f"RVS-{101 + len(orders)}"
                
                safe_filename = f"{order_id}_{final_file_name}"
                file_path = os.path.join(UPLOAD_DIR, safe_filename)
                with open(file_path, "wb") as f:
                    f.write(final_file_bytes)

                orders.append({
                    "id": order_id,
                    "name": cust_name,
                    "phone": cust_phone,
                    "service": selected_service,
                    "copies": copies,
                    "total": total_bill,
                    "payment_mode": payment_mode,
                    "status": "Pending ⏳",
                    "time": datetime.now().strftime("%d-%b %I:%M %p"),
                    "file_path": file_path,
                    "file_name": final_file_name,
                    "file_type": final_file_type
                })
                save_orders(orders)
                st.session_state.order_ready = False
                st.success(f"🎉 మీ ఆర్డర్ విజయవంతంగా నమోదైంది! మీ Order ID: **{order_id}**")

# కుడి కాలమ్: పైన Order Status Tracker, దాని కిందే Scroll Box లో Our Services
with col_right:
    st.subheader("🔍 ఆర్డర్ స్టేటస్ చెక్ చేయండి")
    with st.container(border=True):
        track_id = st.text_input("మీ Order ID ఎంటర్ చేయండి (ఉదా: RVS-101)").strip().upper()
        if st.button("Check Status", use_container_width=True):
            orders = load_orders()
            found = next((o for o in orders if o["id"] == track_id), None)
            if found:
                st.success(f"**పేరు:** {found['name']}\n\n**సర్వీస్:** {found['service']}\n\n**బిల్లు:** ₹{found['total']}\n\n**పేమెంట్:** {found['payment_mode']}\n\n**ప్రస్తుత స్థితి:** {found['status']}")
            else:
                st.error("ఈ Order ID తో ఎలాంటి ఆర్డర్ కనుగొనబడలేదు.")

    st.write("")
    # Track Order బాక్స్ కిందే Our Services Scroll Box (height=320px)
    st.subheader("📋 Our Services (మా సేవలు)")
    with st.container(height=320, border=True):
        st.markdown("""
        <div class="srv-scroll-item" style="border-left-color:#1a237e;">
            <div class="srv-scroll-title">🖨️ జిరాక్స్ & ప్రింటింగ్</div>
            • బ్లాక్ & వైట్ జిరాక్స్ మరియు కలర్ జిరాక్స్<br>
            • ID Card Xerox (B/W) & Original Print (Color)<br>
            • పాస్‌పోర్ట్ సైజు ఫోటోలు<br>
            • లామినేషన్ & స్పైరల్ బైండింగ్
        </div>

        <div class="srv-scroll-item" style="border-left-color:#e91e63;">
            <div class="srv-scroll-title" style="color:#a82068;">🌐 ఆన్‌లైన్ సర్వీసెస్</div>
            • పాన్ కార్డ్ (PAN Card)<br>
            • ఓటర్ కార్డ్ (Voter ID)<br>
            • కుల, ఆదాయ, నివాస ధృవీకరణ పత్రాలు<br>
            • ఇతర మీ-సేవ / ఆన్‌లైన్ సేవలు
        </div>

        <div class="srv-scroll-item" style="border-left-color:#00695c;">
            <div class="srv-scroll-title" style="color:#00695c;">🏦 బ్యాంకింగ్ పాయింట్</div>
            • ఎయిర్‌టెల్ పేమెంట్ బ్యాంక్ సేవలు<br>
            • ఆధార్ ద్వారా నగదు చెల్లింపు (AEPS)<br>
            • నగదు విత్‌డ్రా, నగదు డిపాజిట్, మనీ ట్రాన్స్‌ఫర్
        </div>

        <div class="srv-scroll-item" style="border-left-color:#0077b6;">
            <div class="srv-scroll-title" style="color:#0077b6;">📱 రీఛార్జ్ & సిమ్ కార్డులు</div>
            • అన్ని మొబైల్ & DTH రీఛార్జ్‌లు<br>
            • కొత్త సిమ్ కార్డులు (New SIMs)<br>
            • MNP (మొబైల్ నంబర్ పోర్టబిలిటీ)
        </div>
        """, unsafe_allow_html=True)

st.markdown("<hr><center>📍 పెదపేట జొన్నలగరువు, భీమవరం - 534207 | © RVS జిరాక్స్ & ప్రింట్స్</center>", unsafe_allow_html=True)
