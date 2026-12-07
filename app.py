import base64
import io
import pandas as pd
import streamlit as st
from PIL import Image

st.set_page_config(
    page_title="Agotar BMC — Store & Product Analyzer",
    page_icon="🛍️",
    layout="wide",
)

if "products" not in st.session_state:
    st.session_state.products = []


def image_to_base64(uploaded_file) -> str:
    if uploaded_file is None:
        return ""
    mime = uploaded_file.type or "image/png"
    b64 = base64.b64encode(uploaded_file.getvalue()).decode("utf-8")
    return f"data:{mime};base64,{b64}"


def analyze_image_specs(uploaded_file) -> dict:
    """تحليل تقني للصورة (الأبعاد، الوضوح، وملاءمتها للإعلانات)"""
    if uploaded_file is None:
        return {"res": "بدون صورة", "ad_fit": "غير محدد", "img_bonus": 0.0}
    try:
        img = Image.open(io.BytesIO(uploaded_file.getvalue()))
        w, h = img.size
        ratio = round(w / h, 2) if h > 0 else 1.0

        if w >= 800 and h >= 800:
            quality = f"عالية ({w}x{h})"
            bonus = 5.0
        elif w >= 500 and h >= 500:
            quality = f"متوسطة ({w}x{h})"
            bonus = 2.5
        else:
            quality = f"ضعيفة ({w}x{h})"
            bonus = 0.0

        if 0.75 <= ratio <= 1.35:
            fit = "ممتازة (مربعة/متناسقة)"
        elif ratio < 0.75:
            fit = "عمودية (صالحة لـ TikTok/Reels)"
        else:
            fit = "أفقية (صالحة للمتجر)"

        return {"res": quality, "ad_fit": fit, "img_bonus": bonus}
    except Exception:
        return {"res": "خطأ في القراءة", "ad_fit": "غير محدد", "img_bonus": 0.0}


def evaluate_product(buy: float, sell: float, extra: float, demand: int, comp: int, img_bonus: float) -> dict:
    total_cost = buy + extra
    profit = sell - total_cost
    margin = (profit / sell * 100) if sell > 0 else 0.0
    raw_score = (demand * 5.0) - (comp * 3.5) + (margin * 0.55) + img_bonus
    score = round(min(100.0, max(0.0, raw_score)), 1)

    if profit <= 0:
        verdict = "خسارة (Loss)"
    elif score >= 65 and profit >= 50:
        verdict = "منتج رابح بقوة"
    elif profit > 0:
        verdict = "يستحق التجربة"
    else:
        verdict = "ضعيف"

    return {
        "total_cost": round(total_cost, 2),
        "profit": round(profit, 2),
        "margin": round(margin, 1),
        "score": score,
        "verdict": verdict,
    }


# --- الشريط الجانبي: شعار المتجر والإعدادات ---
with st.sidebar:
    st.header("هوية المتجر")
    store_name = st.text_input("اسم المتجر", value="Agotar BMC")
    logo_file = st.file_uploader("ارفع شعار المتجر (Logo)", type=["png", "jpg", "jpeg", "webp"], key="store_logo")

    if logo_file is not None:
        st.image(logo_file, width=140)

    st.divider()
    st.caption("ربط خارجي (اختياري)")
    external_link = st.text_input("رابط المتجر أو Google Sheet", placeholder="https://...")

# --- رأس الصفحة مع الشعار ---
head_col1, head_col2 = st.columns([1, 5])
with head_col1:
    if logo_file is not None:
        st.image(logo_file, width=100)
with head_col2:
    st.title(f"{store_name} — تحليل وتقييم المنتجات (MAD)")
    if external_link:
        st.markdown(f"الرابط المرتبط: [{external_link}]({external_link})")

tab_eval, tab_global = st.tabs(["1. تحليل الصور وتقييم المنتجات", "2. المنصات العالمية"])

with tab_eval:
    st.subheader("إضافة منتج وتحليل صورته")

    with st.form("product_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)

        with c1:
            p_name = st.text_input("اسم المنتج", placeholder="مثال: مصباح ليلي ذكي")
            p_img = st.file_uploader("صورة المنتج للتحليل", type=["png", "jpg", "jpeg", "webp"])

        with c2:
            p_buy = st.number_input("Buy Price (MAD)", min_value=0.0, value=80.0, step=1.0)
