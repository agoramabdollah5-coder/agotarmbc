import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Agotar BMC - تقييم المنتجات والربح",
    page_icon="📦",
    layout="wide",
)

st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(90deg, #0f172a 0%, #1e293b 100%);
        padding: 18px 24px;
        border-radius: 12px;
        margin-bottom: 18px;
        color: #ffffff;
    }
    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        padding: 0.45rem 1.2rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "products" not in st.session_state:
    st.session_state.products = []


def evaluate_product(buy_price: float, sell_price: float, extra_cost: float, demand: int, competition: int) -> dict:
    total_cost = buy_price + extra_cost
    net_profit = sell_price - total_cost
    margin_pct = (net_profit / sell_price * 100) if sell_price > 0 else 0.0
    score = round(min(100.0, max(0.0, (demand * 5.0) - (competition * 3.5) + (margin_pct * 0.6))), 1)

    if net_profit <= 0:
        verdict = "خسارة / غير مربح"
    elif score >= 65 and net_profit >= 50:
        verdict = "منتج ممتاز للاختبار"
    elif net_profit > 0:
        verdict = "متوسط / يحتاج اختبار حذر"
    else:
        verdict = "ضعيف"

    return {
        "total_cost": round(total_cost, 2),
        "net_profit": round(net_profit, 2),
        "margin_pct": round(margin_pct, 1),
        "score": score,
        "verdict": verdict,
    }


st.markdown(
    """
    <div class="main-header">
        <h2 style="margin:0;">Agotar BMC — تقييم المنتجات والربح (MAD)</h2>
        <p style="margin:4px 0 0 0; opacity:0.85;">حساب التكلفة الإجمالية، صافي الربح بالدرهم المغربي، ونقاط التقييم</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.subheader("إضافة منتج جديد")

with st.form("add_product_form", clear_on_submit=True):
    c1, c2, c3 = st.columns(3)

    with c1:
        name = st.text_input("اسم المنتج", placeholder="مثال: مصباح ليلي ذكي")
        buy = st.number_input("سعر الشراء / الجملة (درهم)", min_value=0.0, value=80.0, step=1.0)

    with c2:
        sell = st.number_input("سعر البيع المقترح (درهم)", min_value=0.0, value=160.0, step=1.0)
        extra = st.number_input("تكلفة التوصيل والإعلان للقطعة (درهم)", min_value=0.0, value=30.0, step=1.0)

    with c3:
        demand = st.slider("الطلب المتوقع في المغرب", min_value=1, max_value=10, value=7)
        competition = st.slider("مستوى المنافسة الحالي", min_value=1, max_value=10, value=5)

    submitted = st.form_submit_button("إضافة وتقييم المنتج")

    if submitted:
        clean_name = name.strip() if name else "منتج بدون اسم"
        res = evaluate_product(buy, sell, extra, demand, competition)
        st.session_state.products.append(
            {
                "المنتج": clean_name,
                "سعر الجملة (MAD)": round(buy, 2),
                "التوصيل والإعلان (MAD)": round(extra, 2),
                "التكلفة الكلية (MAD)": res["total_cost"],
                "سعر البيع (MAD)": round(sell, 2),
                "صافي الربح (MAD)": res["net_profit"],
                "هامش الربح (%)": res["margin_pct"],
                "الطلب": demand,
                "المنافسة": competition,
                "النقاط": res["score"],
                "التقييم": res["verdict"],
            }
        )
        st.success(f"تمت إضافة '{clean_name}' بنجاح.")

st.divider()
st.subheader("جدول المنتجات المقيمة")

if st.session_state.products:
    df = pd.DataFrame(st.session_state.products)
    st.dataframe(df, use_container_width=True)

    col_a, col_b = st.columns([1, 4])
    with col_a:
        if st.button("Reset"):
        st.session_state.products = []
                st.rerun()
