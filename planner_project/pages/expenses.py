import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import date

from database import SessionLocal
from models import Expense

# -------------------------
# Login Check
# -------------------------

if "user_id" not in st.session_state or st.session_state.user_id is None:
    st.warning("Please login first.")
    st.stop()

db = SessionLocal()

st.title("💰 Expense Tracker")

# -------------------------
# Add Expense
# -------------------------

st.subheader("Add Expense")

reason = st.text_input("Reason")

amount = st.number_input(
    "Amount",
    min_value=0.0,
    format="%.2f"
)

payment = st.selectbox(
    "Payment Type",
    ["PhonePe", "Cash"]
)

expense_date = st.date_input(
    "Date",
    value=date.today()
)

if st.button("Add Expense"):

    expense = Expense(
        reason=reason,
        amount=amount,
        payment=payment,
        date=expense_date,
        user_id=st.session_state.user_id
    )

    db.add(expense)
    db.commit()

    st.success("Expense Added")

    st.rerun()

# -------------------------
# Fetch Expenses
# -------------------------

expenses = (
    db.query(Expense)
    .filter(Expense.user_id == st.session_state.user_id)
    .order_by(Expense.date.desc())
    .all()
)

st.divider()

st.subheader("Expense Summary")

total = sum(e.amount for e in expenses)

phonepe_total = sum(
    e.amount for e in expenses
    if e.payment == "PhonePe"
)

cash_total = sum(
    e.amount for e in expenses
    if e.payment == "Cash"
)

col1, col2, col3 = st.columns(3)

col1.metric("Total", f"₹{total:.2f}")
col2.metric("PhonePe", f"₹{phonepe_total:.2f}")
col3.metric("Cash", f"₹{cash_total:.2f}")

# -------------------------
# Expense List
# -------------------------

st.divider()

st.subheader("All Expenses")

if len(expenses) == 0:
    st.info("No expenses added yet.")

for expense in expenses:

    col1, col2 = st.columns([6,1])

    with col1:

        st.write(
            f"**{expense.reason}** | ₹{expense.amount:.2f}"
        )

        st.caption(
            f"{expense.payment} • {expense.date}"
        )

    with col2:

        if st.button(
            "🗑️",
            key=f"delete_expense_{expense.id}"
        ):

            db.delete(expense)
            db.commit()
            st.rerun()

# -------------------------
# Expense Chart
# -------------------------

if expenses:

    df = pd.DataFrame([
        {
            "Reason": e.reason,
            "Amount": e.amount,
            "Payment": e.payment
        }
        for e in expenses
    ])

    fig = px.pie(
        df,
        names="Payment",
        values="Amount",
        title="Expenses by Payment Type"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )