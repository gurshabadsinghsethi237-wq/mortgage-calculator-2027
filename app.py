import streamlit as st
import pandas as pd

st.set_page_config(page_title="Buy Now vs. Wait (2027) Calculator", layout="wide")

st.title("🏡 Buy Now vs. Wait Until 2027: Affordability Calculator")
st.markdown(
    "Compare the financial impact of purchasing a home today versus waiting until 2027 "
    "based on interest rates, home price appreciation, and down payment growth."
)

# --- Sidebar Inputs ---
st.sidebar.header("1. Current Market (Buy Now)")
home_price_now = st.sidebar.number_input("Current Home Price ($)", min_value=50000, value=600000, step=10000)
down_payment_now = st.sidebar.number_input("Current Down Payment ($)", min_value=5000, value=120000, step=5000)
rate_now = st.sidebar.slider("Current Mortgage Rate (%)", min_value=1.0, max_value=12.0, value=5.25, step=0.05)
loan_term_years = st.sidebar.selectbox("Amortization Period (Years)", [15, 20, 25, 30], index=2)

st.sidebar.header("2. 2027 Projections (Wait)")
price_change_pct = st.sidebar.slider("Expected Home Price Change (%)", min_value=-15.0, max_value=20.0, value=3.0, step=0.5)
rate_2027 = st.sidebar.slider("Projected 2027 Mortgage Rate (%)", min_value=1.0, max_value=12.0, value=4.50, step=0.05)
extra_monthly_savings = st.sidebar.number_input("Extra Monthly Savings While Waiting ($)", min_value=0, value=1000, step=100)
monthly_rent_while_waiting = st.sidebar.number_input("Current Monthly Rent ($)", min_value=0, value=2200, step=100)
savings_yield_pct = st.sidebar.slider("Annual Return on Saved Cash (%)", min_value=0.0, max_value=10.0, value=4.0, step=0.25)

# --- Helper Calculation Function ---
def calculate_mortgage(principal, annual_rate, years):
    if principal <= 0:
        return 0.0, 0.0
    monthly_rate = (annual_rate / 100) / 12
    total_payments = years * 12
    if monthly_rate == 0:
        monthly_pmt = principal / total_payments
    else:
        monthly_pmt = principal * (monthly_rate * (1 + monthly_rate) ** total_payments) / ((1 + monthly_rate) ** total_payments - 1)
    return monthly_pmt

def remaining_balance(principal, annual_rate, years, months_paid):
    if principal <= 0:
        return 0.0
    monthly_rate = (annual_rate / 100) / 12
    total_payments = years * 12
    if monthly_rate == 0:
        return max(0.0, principal * (1 - months_paid / total_payments))
    factor = (1 + monthly_rate) ** total_payments
    paid_factor = (1 + monthly_rate) ** months_paid
    return principal * (factor - paid_factor) / (factor - 1)

# --- Scenario A: Buy Now ---
loan_now = max(0, home_price_now - down_payment_now)
pmt_now = calculate_mortgage(loan_now, rate_now, loan_term_years)

# 5-Year Snapshot (60 months)
bal_after_5yr_now = remaining_balance(loan_now, rate_now, loan_term_years, 60)
principal_paid_5yr_now = loan_now - bal_after_5yr_now
interest_paid_5yr_now = (pmt_now * 60) - principal_paid_5yr_now

# --- Scenario B: Wait 1 Year (Until 2027) ---
home_price_2027 = home_price_now * (1 + price_change_pct / 100)
down_payment_2027 = (
    down_payment_now * (1 + savings_yield_pct / 100)
    + (extra_monthly_savings * 12)
)
loan_2027 = max(0, home_price_2027 - down_payment_2027)
pmt_2027 = calculate_mortgage(loan_2027, rate_2027, loan_term_years)

# 5-Year Snapshot (12 months renting + 48 months owning)
rent_cost_yr1 = monthly_rent_while_waiting * 12
bal_after_4yr_wait = remaining_balance(loan_2027, rate_2027, loan_term_years, 48)
principal_paid_4yr_wait = loan_2027 - bal_after_4yr_wait
interest_paid_4yr_wait = (pmt_2027 * 48) - principal_paid_4yr_wait
total_unrecoverable_wait = rent_cost_yr1 + interest_paid_4yr_wait

# --- Display Key Metrics ---
col1, col2, col3 = st.columns(3)

pmt_diff = pmt_2027 - pmt_now
col1.metric(
    label="Monthly Mortgage Payment (2027 vs. Now)",
    value=f"${pmt_2027:,.0f}/mo",
    delta=f"${pmt_diff:,.0f}/mo vs. ${pmt_now:,.0f} now",
    delta_color="inverse"
)

price_diff = home_price_2027 - home_price_now
col2.metric(
    label="Projected 2027 Home Price",
    value=f"${home_price_2027:,.0f}",
    delta=f"${price_diff:,.0f} ({price_change_pct:+.1f}%)",
    delta_color="inverse"
)

dp_diff = down_payment_2027 - down_payment_now
col3.metric(
    label="2027 Down Payment Saved",
    value=f"${down_payment_2027:,.0f}",
    delta=f"+${dp_diff:,.0f} saved"
)

st.divider()

# --- Comparison Table ---
st.subheader("📊 5-Year Financial Comparison")

comparison_data = {
    "Metric": [
        "Purchase Price",
        "Down Payment",
        "Starting Mortgage Loan",
        "Interest Rate",
        "Monthly Mortgage Payment",
        "5-Year Rent Paid",
        "5-Year Mortgage Interest Paid",
        "Total Unrecoverable Cost (Rent + Interest)",
        "Equity Built via Principal Paydown (5 Yrs)"
    ],
    "Buy Now (2026)": [
        f"${home_price_now:,.0f}",
        f"${down_payment_now:,.0f}",
        f"${loan_now:,.0f}",
        f"{rate_now:.2f}%",
        f"${pmt_now:,.0f}",
        "$0",
        f"${interest_paid_5yr_now:,.0f}",
        f"${interest_paid_5yr_now:,.0f}",
        f"${principal_paid_5yr_now:,.0f}"
    ],
    "Wait Until 2027 (1 Yr)": [
        f"${home_price_2027:,.0f}",
        f"${down_payment_2027:,.0f}",
        f"${loan_2027:,.0f}",
        f"{rate_2027:.2f}%",
        f"${pmt_2027:,.0f}",
        f"${rent_cost_yr1:,.0f}",
        f"${interest_paid_4yr_wait:,.0f}",
        f"${total_unrecoverable_wait:,.0f}",
        f"${principal_paid_4yr_wait:,.0f}"
    ]
}

df = pd.DataFrame(comparison_data)
st.table(df)

# --- Summary Takeaway ---
net_unrecoverable_diff = interest_paid_5yr_now - total_unrecoverable_wait
if net_unrecoverable_diff > 0:
    st.success(
        f"**Waiting until 2027 saves ~${net_unrecoverable_diff:,.0f}** in unrecoverable costs (rent + interest) "
        f"over the next 5 years based on your assumptions."
    )
else:
    st.info(
        f"**Buying now saves ~${abs(net_unrecoverable_diff):,.0f}** in unrecoverable costs over 5 years, "
        f"and builds **${principal_paid_5yr_now - principal_paid_4yr_wait:,.0f}** more in loan principal equity."
    )
