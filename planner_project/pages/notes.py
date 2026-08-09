import os
import uuid
import streamlit as st

from database import SessionLocal
from models import Note, Category, NoteImage


# -------------------------
# Upload Folder
# -------------------------

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# -------------------------
# Login Check
# -------------------------

if "user_id" not in st.session_state or st.session_state.user_id is None:
    st.warning("Please login first.")
    st.stop()


# -------------------------
# Database
# -------------------------

db = SessionLocal()


try:

    st.title("📝 Notes")

    # -------------------------
    # Load Categories
    # -------------------------

    categories = (
        db.query(Category)
        .filter(
            Category.user_id == st.session_state.user_id
        )
        .all()
    )

    if len(categories) == 0:
        st.info("Create a category first.")
        st.stop()

    category_map = {
        category.name: category.id
        for category in categories
    }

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

    # -------------------------
    # Save Note
    # -------------------------

    if st.button("Save Note"):

        if not title.strip():
            st.warning("Please enter a title.")
            st.stop()

        # Create note
        note = Note(
            title=title,
            content=content,
            category_id=category_map[selected_category],
            user_id=st.session_state.user_id
        )

        db.add(note)

        # Generate note.id
        db.flush()

        # -------------------------
        # Save Image
        # -------------------------

        if image:

            extension = image.name.split(".")[-1]

            filename = f"{uuid.uuid4()}.{extension}"

            image_path = os.path.join(
                UPLOAD_FOLDER,
                filename
            )

            with open(image_path, "wb") as f:
                f.write(image.getbuffer())

            note_image = NoteImage(
                image_path=image_path,
                note_id=note.id
            )

            db.add(note_image)

        # -------------------------
        # Commit
        # -------------------------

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
        .filter(
            Note.user_id == st.session_state.user_id
        )
        .order_by(
            Note.id.desc()
        )
        .all()
    )

    if len(notes) == 0:

        st.info("No notes yet.")

    else:

        for note in notes:

            with st.expander(note.title):

                st.write(
                    f"**Category:** {note.category.name}"
                )

                if note.content:
                    st.write(note.content)

                # Display images
                for note_image in note.images:

                    if os.path.exists(
                        note_image.image_path
                    ):
                        st.image(
                            note_image.image_path
                        )

                # Delete note
                if st.button(
                    "Delete",
                    key=f"delete_note_{note.id}"
                ):

                    # Delete image files
                    for note_image in note.images:

                        if os.path.exists(
                            note_image.image_path
                        ):
                            os.remove(
                                note_image.image_path
                            )

                    db.delete(note)
                    db.commit()

                    st.success("Note deleted!")

                    st.rerun()

finally:

    db.close()
