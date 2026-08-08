import os
import uuid
import streamlit as st

from database import SessionLocal
from models import Note, Category

UPLOAD_FOLDER = "uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# -------------------------
# Login Check
# -------------------------

if "user_id" not in st.session_state or st.session_state.user_id is None:
    st.warning("Please login first.")
    st.stop()

db = SessionLocal()

st.title("📝 Notes")

# -------------------------
# Load Categories
# -------------------------

categories = (
    db.query(Category)
    .filter(Category.user_id == st.session_state.user_id)
    .all()
)

if len(categories) == 0:
    st.info("Create a category first.")
    st.stop()

category_map = {c.name: c.id for c in categories}

# -------------------------
# Create Note
# -------------------------

st.subheader("Create Note")

title = st.text_input("Title")

selected_category = st.selectbox(
    "Category",
    list(category_map.keys())
)

content = st.text_area(
    "Content",
    height=250
)

image = st.file_uploader(
    "Attach Screenshot",
    type=["png", "jpg", "jpeg"]
)

if st.button("Save Note"):

    image_path = None

    if image:

        extension = image.name.split(".")[-1]

        filename = f"{uuid.uuid4()}.{extension}"

        image_path = os.path.join(
            UPLOAD_FOLDER,
            filename
        )

        with open(image_path, "wb") as f:
            f.write(image.getbuffer())

    note = Note(
        title=title,
        content=content,
        image=image_path,
        category_id=category_map[selected_category],
        user_id=st.session_state.user_id
    )

    db.add(note)
    db.commit()

    st.success("Note Saved!")

    st.rerun()

# -------------------------
# View Notes
# -------------------------

st.divider()

st.subheader("Your Notes")

notes = (
    db.query(Note)
    .filter(Note.user_id == st.session_state.user_id)
    .order_by(Note.id.desc())
    .all()
)

if len(notes) == 0:
    st.info("No notes yet.")

for note in notes:

    with st.expander(note.title):

        st.write(f"**Category:** {note.category.name}")

        st.write(note.content)

        if note.image:
            st.image(note.image)

        if st.button(
            "Delete",
            key=f"delete_note_{note.id}"
        ):

            if note.image and os.path.exists(note.image):
                os.remove(note.image)

            db.delete(note)
            db.commit()

            st.rerun()