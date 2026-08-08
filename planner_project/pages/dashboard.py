import streamlit as st

from database import SessionLocal
from models import Category, Note, Expense

if "user_id" not in st.session_state or st.session_state.user_id is None:
    st.warning("Please login first.")
    st.stop()

db = SessionLocal()

st.title("🏠 Dashboard")

categories = db.query(Category).filter(
    Category.user_id == st.session_state.user_id
).count()

notes = db.query(Note).filter(
    Note.user_id == st.session_state.user_id
).count()

expenses = db.query(Expense).filter(
    Expense.user_id == st.session_state.user_id
).all()

total = sum(e.amount for e in expenses)

c1, c2, c3 = st.columns(3)

c1.metric("Categories", categories)
c2.metric("Notes", notes)
c3.metric("Expenses", f"₹{total:.2f}")

st.divider()

st.subheader("Recent Notes")

recent_notes = (
    db.query(Note)
    .filter(Note.user_id == st.session_state.user_id)
    .order_by(Note.id.desc())
    .limit(5)
    .all()
)

if recent_notes:

    for note in recent_notes:
        st.write(f"• **{note.title}**")

else:
    st.info("No notes yet.")