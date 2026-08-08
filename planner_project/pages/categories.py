import streamlit as st

from database import SessionLocal
from models import Category

# Redirect if not logged in
if "user_id" not in st.session_state or st.session_state.user_id is None:
    st.warning("Please login first.")
    st.stop()

db = SessionLocal()

st.title("📁 Categories")

# -----------------------
# Add Category
# -----------------------

st.subheader("Create Category")

category_name = st.text_input("Category Name")

if st.button("Add Category"):

    if category_name.strip():

        category = Category(
            name=category_name.strip(),
            user_id=st.session_state.user_id
        )

        db.add(category)
        db.commit()

        st.success("Category added!")

        st.rerun()

# -----------------------
# List Categories
# -----------------------

st.divider()

st.subheader("Your Categories")

categories = (
    db.query(Category)
    .filter(Category.user_id == st.session_state.user_id)
    .order_by(Category.name)
    .all()
)

if not categories:
    st.info("No categories yet.")

for category in categories:

    col1, col2 = st.columns([5, 1])

    with col1:
        st.write(f"📂 **{category.name}**")

    with col2:

        if st.button(
            "🗑️",
            key=f"delete_{category.id}"
        ):
            db.delete(category)
            db.commit()
            st.rerun()