import streamlit as st
import qrcode
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

st.set_page_config(page_title="RVS Shop QR Generator", page_icon="📱", layout="centered")

st.title("🖨️ RVS Xerox & Prints - Shop QR Poster")

# ఇక్కడ మీ అసలైన Streamlit Live Link పేస్ట్ చేయండి!
app_url = st.text_input(
    "https://rvs-xerox-prints-onlineservices.streamlit.app/",
    placeholder="ఉదా: https://streamlit.app"
)

if app_url and "localhost" not in app_url and app_url.startswith("http"):
    # హై-కాంట్రాస్ట్ బ్లాక్ & వైట్ QR (ఏ ఫోన్ కెమెరా అయినా 1 సెకనులో స్కాన్ చేస్తుంది)
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=14,
        border=3,
    )
    qr.add_data(app_url.strip())
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    qr_img = qr_img.resize((430, 430))

    # పోస్టర్ డిజైన్
    poster = Image.new("RGB", (650, 880), "white")
    draw = ImageDraw.Draw(poster)

    draw.rectangle([0, 0, 650, 160], fill="#1E3A8A")
    draw.rectangle([0, 800, 650, 880], fill="#EFF6FF")
    draw.rectangle([10, 10, 640, 870], outline="#1E3A8A", width=6)

    try:
        font_title = ImageFont.truetype("arialbd.ttf", 38)
        font_sub = ImageFont.truetype("arial.ttf", 22)
        font_scan = ImageFont.truetype("arialbd.ttf", 30)
        font_foot = ImageFont.truetype("arialbd.ttf", 20)
    except:
        font_title = font_sub = font_scan = font_foot = ImageFont.load_default()

    draw.text((325, 55), "RVS XEROX & PRINTS", fill="white", font=font_title, anchor="mm")
    draw.text((325, 110), "Jonnalagaruvu, Bhimavaram - 534207", fill="#DBEAFE", font=font_sub, anchor="mm")

    poster.paste(qr_img, (110, 195))

    draw.text((325, 670), "SCAN TO ORDER PRINTS", fill="#1E3A8A", font=font_scan, anchor="mm")
    draw.text((325, 715), "Xerox • Color Print • ID Cards • Online Services", fill="#475569", font=font_sub, anchor="mm")
    draw.text((325, 755), "No WhatsApp Needed! Fast & Easy", fill="#16A34A", font=font_foot, anchor="mm")
    draw.text((325, 840), "Call / WhatsApp:  8522868463", fill="#1E3A8A", font=font_foot, anchor="mm")

    c1, c2, c3 = st.columns([1, 2, 1])
    c2.image(poster, caption="ప్రింట్ చేయడానికి సిద్ధంగా ఉన్న QR పోస్టర్", use_container_width=True)

    buf = BytesIO()
    poster.save(buf, format="PNG")
    st.download_button(
        label="📥 HD QR పోస్టర్ డౌన్‌లోడ్ చేయండి",
        data=buf.getvalue(),
        file_name="RVS_Shop_QR_Poster.png",
        mime="image/png",
        type="primary",
        use_container_width=True
    )
elif "localhost" in app_url:
    st.error("⚠️ 'localhost' లింక్ మొబైల్‌లో పనిచేయదు! దయచేసి మీ Streamlit Cloud లైవ్ లింక్ ఇవ్వండి.")
