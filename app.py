import os
from pathlib import Path
from datetime import datetime

import streamlit as st
import pandas as pd
import plotly.express as px

from dotenv import load_dotenv
from groq import Groq


# ==================================================
# 1. CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env", override=True)

API_KEY = os.getenv("GROQ_API_KEY")

MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)

REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


st.set_page_config(
    page_title="AI Business Intelligence Agent",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# 2. CUSTOM DASHBOARD DESIGN
# ==================================================

st.markdown(
    """
    <style>
    .stApp {
        background-color: #f4f7fb;
    }

    .main-header {
        background: linear-gradient(
            120deg, #102a43, #1d4e89
        );
        padding: 28px;
        border-radius: 18px;
        color: white;
        margin-bottom: 24px;
    }

    .main-header h1 {
        color: white;
        margin-bottom: 8px;
    }

    .main-header p {
        color: #dbeafe;
        font-size: 16px;
    }

    .section-title {
        color: #17324d;
        font-size: 23px;
        font-weight: 700;
        margin-top: 20px;
        margin-bottom: 12px;
    }

    .stMetric {
        background: white;
        padding: 18px;
        border-radius: 14px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 2px 8px #00000008;
    }

    div[data-testid="stForm"] {
        background: white;
        padding: 22px;
        border-radius: 16px;
        border: 1px solid #e2e8f0;
    }

    .stButton button,
    .stFormSubmitButton button {
        border-radius: 10px;
        font-weight: 600;
        min-height: 45px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==================================================
# 3. HELPER FUNCTIONS
# ==================================================

def format_rupees(value):
    return f"₹{value:,.0f}"


def calculate_kpis(data):

    revenue = data["revenue"]
    expenses = data["expenses"]
    previous_revenue = data["previous_revenue"]

    profit = revenue - expenses

    profit_margin = (
        profit / revenue * 100
        if revenue > 0 else 0
    )

    revenue_growth = (
        (revenue - previous_revenue)
        / previous_revenue * 100
        if previous_revenue > 0 else None
    )

    average_order_value = (
        revenue / data["orders"]
        if data["orders"] > 0 else 0
    )

    return {
        "Revenue": revenue,
        "Expenses": expenses,
        "Profit": profit,
        "Profit Margin (%)": round(profit_margin, 2),
        "Revenue Growth (%)": (
            round(revenue_growth, 2)
            if revenue_growth is not None
            else None
        ),
        "Customers": data["customers"],
        "Orders": data["orders"],
        "Average Order Value": round(
            average_order_value, 2
        )
    }


def get_groq_client():

    if not API_KEY:
        raise ValueError(
            "GROQ_API_KEY missing. Check your .env file."
        )

    return Groq(api_key=API_KEY)


# ==================================================
# 4. AI BUSINESS INTELLIGENCE AGENT
# ==================================================

def analyze_business(data, kpis):

    client = get_groq_client()

    prompt = f"""
You are an expert Business Intelligence Agent.

Business Name: {data['business_name']}

Business Metrics:
{kpis}

Analyze the business and create a professional report.

Include these sections:

1. Executive Summary
2. Business Performance
3. Important Insights
4. Potential Risks
5. Growth Opportunities
6. Prioritized 30-Day Action Plan
7. Key Metrics to Monitor Next Month

Use simple professional English.

Use only the provided business data.
Do not invent facts or claim that actions have
already been executed.

Clearly identify recommendations as suggestions.
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a professional "
                    "Business Intelligence Agent."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3
    )

    return response.choices[0].message.content


# ==================================================
# 5. AUTOMATIC REPORT GENERATOR
# ==================================================

def save_report(data, kpis, analysis):

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    safe_name = "".join(
        character if character.isalnum()
        else "_"
        for character in data["business_name"]
    )

    filename = f"{safe_name}_{timestamp}.md"

    filepath = REPORT_DIR / filename

    report = f"""
# 📊 AI Business Intelligence Report

**Business:** {data['business_name']}

**Generated:** {datetime.now().strftime("%d-%m-%Y %H:%M:%S")}

## Business Performance

| Metric | Value |
|---|---:|
| Revenue | {format_rupees(kpis['Revenue'])} |
| Expenses | {format_rupees(kpis['Expenses'])} |
| Profit | {format_rupees(kpis['Profit'])} |
| Profit Margin | {kpis['Profit Margin (%)']}% |
| Revenue Growth | {kpis['Revenue Growth (%)']}% |
| Customers | {kpis['Customers']} |
| Orders | {kpis['Orders']} |
| Average Order Value | {format_rupees(kpis['Average Order Value'])} |

## 🤖 AI Business Analysis

{analysis}
"""

    filepath.write_text(
        report,
        encoding="utf-8"
    )

    return filepath, report


# ==================================================
# 6. SIDEBAR
# ==================================================

with st.sidebar:

    st.title("⚙️ Agent Settings")

    st.caption("AI Business Intelligence System")

    st.divider()

    st.markdown("### 🤖 AI Model")

    st.code(MODEL, language="text")

    st.markdown("### ⚡ Automation")

    st.write("✅ Business KPI calculation")
    st.write("✅ AI-powered business analysis")
    st.write("✅ Automatic report generation")
    st.write("✅ Local report storage")

    st.divider()

    st.caption(
        "Reports are saved inside the project's "
        "reports folder."
    )


# ==================================================
# 7. DASHBOARD HEADER
# ==================================================

st.markdown(
    """
    <div class="main-header">
        <h1>📊 AI Business Intelligence Agent</h1>
        <p>
        Intelligent business analytics, AI insights
        and automated growth recommendations.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# ==================================================
# 8. BUSINESS DATA INPUT
# ==================================================

st.markdown(
    '<div class="section-title">🏢 Business Information</div>',
    unsafe_allow_html=True
)

with st.form("business_form"):

    business_name = st.text_input(
        "Business Name",
        value="My Business"
    )

    col1, col2 = st.columns(2)

    with col1:

        revenue = st.number_input(
            "💰 Current Revenue (₹)",
            min_value=0.0,
            value=100000.0,
            step=1000.0
        )

        expenses = st.number_input(
            "💸 Total Expenses (₹)",
            min_value=0.0,
            value=60000.0,
            step=1000.0
        )

        customers = st.number_input(
            "👥 Total Customers",
            min_value=0,
            value=100,
            step=1
        )

    with col2:

        previous_revenue = st.number_input(
            "📈 Previous Period Revenue (₹)",
            min_value=0.0,
            value=80000.0,
            step=1000.0
        )

        orders = st.number_input(
            "🛒 Total Orders",
            min_value=0,
            value=150,
            step=1
        )

    submitted = st.form_submit_button(
        "🚀 Analyze Business Automatically",
        use_container_width=True
    )


# ==================================================
# 9. EXECUTE BUSINESS AGENT
# ==================================================

if submitted:

    if not business_name.strip():

        st.warning("⚠️ Please enter a business name.")

    elif expenses > revenue:

        st.warning(
            "⚠️ Expenses are higher than revenue. "
            "The Agent will analyze this as a loss."
        )

    data = {
        "business_name": business_name.strip(),
        "revenue": revenue,
        "expenses": expenses,
        "previous_revenue": previous_revenue,
        "customers": customers,
        "orders": orders
    }

    with st.spinner(
        "🤖 AI Agent is analyzing your business..."
    ):

        try:

            kpis = calculate_kpis(data)

            analysis = analyze_business(data, kpis)

            filepath, report = save_report(
                data,
                kpis,
                analysis
            )

            st.session_state["business_data"] = data
            st.session_state["kpis"] = kpis
            st.session_state["analysis"] = analysis
            st.session_state["filepath"] = str(filepath)
            st.session_state["report"] = report

            st.success(
                "🎉 Business analysis completed! "
                "Report saved automatically."
            )

        except Exception as error:

            st.error(
                "❌ Agent could not complete the analysis."
            )

            st.warning(
                "Check your Groq API key, model name "
                "and internet connection."
            )

            st.code(str(error))


# ==================================================
# 10. BUSINESS KPI DASHBOARD
# ==================================================

if "kpis" in st.session_state:

    kpis = st.session_state["kpis"]

    data = st.session_state["business_data"]

    st.markdown(
        '<div class="section-title">📈 Business Performance</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "💰 Revenue",
            format_rupees(kpis["Revenue"])
        )

    with col2:
        st.metric(
            "💵 Profit",
            format_rupees(kpis["Profit"])
        )

    with col3:
        st.metric(
            "📊 Profit Margin",
            f"{kpis['Profit Margin (%)']}%"
        )

    with col4:

        growth = kpis["Revenue Growth (%)"]

        st.metric(
            "📈 Revenue Growth",
            f"{growth}%" if growth is not None else "N/A"
        )


    # ---------------------------------------------
    # 11. BUSINESS CHARTS
    # ---------------------------------------------

    st.markdown(
        '<div class="section-title">📊 Business Analytics</div>',
        unsafe_allow_html=True
    )

    chart1, chart2 = st.columns(2)

    with chart1:

        chart_data = pd.DataFrame({
            "Category": ["Revenue", "Expenses", "Profit"],
            "Amount": [
                kpis["Revenue"],
                kpis["Expenses"],
                kpis["Profit"]
            ]
        })

        fig = px.bar(
            chart_data,
            x="Category",
            y="Amount",
            title="Revenue vs Expenses vs Profit",
            text_auto=".2s"
        )

        fig.update_layout(
            template="plotly_white",
            showlegend=False,
            margin=dict(l=10, r=10, t=50, b=10)
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with chart2:

        pie_data = pd.DataFrame({
            "Category": ["Expenses", "Profit"],
            "Amount": [
                kpis["Expenses"],
                kpis["Profit"]
            ]
        })

        fig2 = px.pie(
            pie_data,
            names="Category",
            values="Amount",
            title="Revenue Distribution",
            hole=0.5
        )

        fig2.update_layout(
            template="plotly_white",
            margin=dict(l=10, r=10, t=50, b=10)
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )


    # ---------------------------------------------
    # 12. AI INSIGHTS
    # ---------------------------------------------

    st.markdown(
        '<div class="section-title">🤖 AI Business Insights</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        st.markdown(
            st.session_state["analysis"]
        )


    # ---------------------------------------------
    # 13. AUTOMATED REPORT
    # ---------------------------------------------

    st.markdown(
        '<div class="section-title">📁 Automated Report</div>',
        unsafe_allow_html=True
    )

    st.success(
        f"Report saved successfully: "
        f"{st.session_state['filepath']}"
    )

    st.download_button(
        label="⬇️ Download Business Report",
        data=st.session_state["report"],
        file_name="business_intelligence_report.md",
        mime="text/markdown",
        use_container_width=True
    )

    st.caption(
        "Your report is stored locally in the reports folder."
    )


# ==================================================
# 14. FOOTER
# ==================================================

st.divider()

st.caption(
    "📊 AI Business Intelligence Agent | "
    "Powered by Python, Streamlit and Groq"
)
