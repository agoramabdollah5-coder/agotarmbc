import os
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Agotar BMC — تقييم المنتجات والربح",
    page_icon="📦",
    layout="wide",
)

st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(90deg, #0f172a 0%, #1e293b 100%);
        padding: 16px 20px;
        border-radius: 12px;
        margin-bottom: 18px;
        color: #f8fafc;
    }
    .stButton > button {
        border-radius: 10px;
        font-weight: 700;
        padding: 0.55rem 1.1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "products" not in st.session_state:
    st.session_state.products = [
        {
            "المنتج": "Twister arm exerciser",
            "سعر الشراء (درهم)": 75.0,
            "سعر البيع (درهم)": 149.0,
            "تكلفة الشحن/إعلان (درهم)": 30.0,
            "الطلب المتوقع (1-10)": 8,
            "المنافسة (1-10)": 4,
        },
        {
            "المنتج": "تيرمومتر رقمي",
            "سعر الشراء (درهم)": 130.0,
            "سعر البيع (درهم)": 200.0,
            "تكلفة الشحن/إعلان (درهم)": 25.0,
            "الطلب المتوقع (1-10)": 7,
            "المنافسة (1-10)": 5,
        },
    ]

head_col1, head_col2 = st.columns([1, 8], vertical_alignment="center")
with head_col1:
    if os.path.exists("logo.png"):
        st.image("logo.png", width=70)
    else:
        st.markdown("### 📦")
with head_col2:
    st.markdown(
        """
        <div class="main-header">
            <h2 style="margin:0; color:#f8fafc;">Agotar BMC</h2>
            <p style="margin:4px 0 0 0; color:#cbd5e1;">حساب هامش الربح وترتيب المنتجات بالسوق المغربي (بالدرهم)</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def evaluate_row(row: dict) -> dict:
    buy_price = float(row["سعر الشراء (درهم)"])
    sell_price = float(row["سعر البيع (درهم)"])
    extra_cost = float(row["تكلفة الشحن/إعلان (درهم)"])
    demand = int(row["الطلب المتوقع (1-10)"])
    competition = int(row["المنافسة (1-10)"])

    net_profit = round(sell_price - buy_price - extra_cost, 2)
    margin_pct = round((net_profit / sell_price) * 100, 1) if sell_price > 0 else 0.0

    raw_score = (demand * 9.0) - (competition * 5.0) + (margin_pct * 0.45)
    score = round(max(10.0, min(99.0, raw_score)), 1)

    if competition <= 3:
        comp_status = "منافسة منخفضة (فرصة)"
    elif competition <= 6:
        comp_status = "منافسة متوسطة"
    else:
        comp_status = "منافسة عالية"

    return {
        **row,
        "صافي الربح (درهم)": net_profit,
        "هامش الربح (%)": margin_pct,
        "حالة المنافسة": comp_status,
        "نقطة التقييم": score,
    }


st.subheader("إضافة منتج جديد")
with st.form("add_product_form", clear_on_submit=True):
    c1, c2, c3 = st.columns(3)
    with c1:
        name = st.text_input("اسم المنتج", placeholder="مثال: مصباح ليلي ذكي")
        buy = st.number_input("سعر الشراء / الجملة (درهم)", min_value=0.0, value=80.0, step=5.0)
    with c2:
        sell = st.number_input("سعر البيع المقترح (درهم)", min_value=0.0, value=160.0, step=5.0)
        extra = st.number_input("تكلفة التوصيل والإعلان للقطعة (درهم)", min_value=0.0, value=30.0, step=5.0)
    with c3:
        demand = st.slider("الطلب المتوقع في المغرب", min_value=1, max_value=10, value=7)
        competition = st.slider("مستوى المنافسة الحالي", min_value=1, max_value=10, value=4)

    submitted = st.form_submit_button("إضافة وتقييم المنتج")
    if submitted:
        clean_name = name.strip() if name else "منتج بدون اسم"
        st.session_state.products.append(
