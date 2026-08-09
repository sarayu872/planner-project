import os
import uuid
import streamlit as st

from database import SessionLocal
from models import Note, Category, NoteImage


# -------------------------
# Upload Folder
# -------------------------

UPLOAD_FOLDER = "uploads"

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)


# -------------------------
# Login Check
# -------------------------

if (
    "user_id" not in st.session_state
    or st.session_state.user_id is None
):
    st.warning("Please login first.")
    st.stop()


# -------------------------
# Database
# -------------------------

db = SessionLocal()


try:

    st.title("📝 Notes")

    # =====================================================
    # LOAD CATEGORIES
    # =====================================================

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

    # =====================================================
    # CREATE NOTE
    # =====================================================

    st.subheader("Create Note")

    title = st.text_input(
        "Title",
        key="new_note_title"
    )

    selected_category = st.selectbox(
        "Category",
        list(category_map.keys()),
        key="new_note_category"
    )

    content = st.text_area(
        "Content",
        height=250,
        key="new_note_content"
    )

    image = st.file_uploader(
        "Attach Screenshot",
        type=["png", "jpg", "jpeg"],
        key="new_note_image"
    )

    # -------------------------
    # Save Note
    # -------------------------

    if st.button(
        "💾 Save Note",
        key="save_new_note"
    ):

        if not title.strip():

            st.warning(
                "Please enter a title."
            )
            st.stop()

        # Create Note
        note = Note(
            title=title.strip(),
            content=content,
            category_id=category_map[
                selected_category
            ],
            user_id=st.session_state.user_id
        )

        db.add(note)

        # Generate note ID
        db.flush()

        # -------------------------
        # Save Image
        # -------------------------

        if image:

            extension = image.name.split(".")[-1]

            filename = (
                f"{uuid.uuid4()}.{extension}"
            )

            image_path = os.path.join(
                UPLOAD_FOLDER,
                filename
            )

            with open(
                image_path,
                "wb"
            ) as f:

                f.write(
                    image.getbuffer()
                )

            note_image = NoteImage(
                image_path=image_path,
                note_id=note.id
            )

            db.add(note_image)

        # -------------------------
        # Commit
        # -------------------------

        db.commit()

        st.success(
            "Note saved successfully! ✅"
        )

        st.rerun()

    # =====================================================
    # VIEW NOTES
    # =====================================================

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

        st.info(
            "No notes yet. Create your first note above!"
        )

    else:

        # =================================================
        # EACH NOTE
        # =================================================

        for note in notes:

            edit_key = f"edit_mode_{note.id}"

            # ---------------------------------------------
            # NOTE EXPANDER
            # ---------------------------------------------

            with st.expander(
                note.title
            ):

                # =================================================
                # EDIT MODE
                # =================================================

                if st.session_state.get(
                    edit_key,
                    False
                ):

                    st.subheader(
                        "✏️ Edit Note"
                    )

                    # -------------------------
                    # Edit Title
                    # -------------------------

                    new_title = st.text_input(
                        "Title",
                        value=note.title,
                        key=f"edit_title_{note.id}"
                    )

                    # -------------------------
                    # Edit Category
                    # -------------------------

                    category_names = list(
                        category_map.keys()
                    )

                    current_category = (
                        note.category.name
                    )

                    if current_category in category_names:

                        current_index = (
                            category_names.index(
                                current_category
                            )
                        )

                    else:

                        current_index = 0

                    new_category = st.selectbox(
                        "Category",
                        category_names,
                        index=current_index,
                        key=f"edit_category_{note.id}"
                    )

                    # -------------------------
                    # Edit Content
                    # -------------------------

                    new_content = st.text_area(
                        "Content",
                        value=note.content or "",
                        height=250,
                        key=f"edit_content_{note.id}"
                    )

                    # -------------------------
                    # Existing Images
                    # -------------------------

                    if note.images:

                        st.write(
                            "**Attached Images:**"
                        )

                        for note_image in note.images:

                            if os.path.exists(
                                note_image.image_path
                            ):

                                st.image(
                                    note_image.image_path
                                )

                    # -------------------------
                    # Add New Image
                    # -------------------------

                    new_image = st.file_uploader(
                        "Add another image",
                        type=[
                            "png",
                            "jpg",
                            "jpeg"
                        ],
                        key=f"edit_image_{note.id}"
                    )

                    # -------------------------
                    # Save / Cancel
                    # -------------------------

                    col1, col2 = st.columns(2)

                    with col1:

                        if st.button(
                            "💾 Save Changes",
                            key=f"save_edit_{note.id}"
                        ):

                            if not new_title.strip():

                                st.warning(
                                    "Title cannot be empty."
                                )

                                st.stop()

                            # Update title
                            note.title = (
                                new_title.strip()
                            )

                            # Update content
                            note.content = (
                                new_content
                            )

                            # Update category
                            note.category_id = (
                                category_map[
                                    new_category
                                ]
                            )

                            # -------------------------
                            # Save New Image
                            # -------------------------

                            if new_image:

                                extension = (
                                    new_image.name
                                    .split(".")[-1]
                                )

                                filename = (
                                    f"{uuid.uuid4()}."
                                    f"{extension}"
                                )

                                image_path = (
                                    os.path.join(
                                        UPLOAD_FOLDER,
                                        filename
                                    )
                                )

                                with open(
                                    image_path,
                                    "wb"
                                ) as f:

                                    f.write(
                                        new_image.getbuffer()
                                    )

                                new_note_image = NoteImage(
                                    image_path=image_path,
                                    note_id=note.id
                                )

                                db.add(
                                    new_note_image
                                )

                            db.commit()

                            st.session_state[
                                edit_key
                            ] = False

                            st.success(
                                "Note updated successfully! ✅"
                            )

                            st.rerun()

                    with col2:

                        if st.button(
                            "❌ Cancel",
                            key=f"cancel_edit_{note.id}"
                        ):

                            st.session_state[
                                edit_key
                            ] = False

                            st.rerun()

                # =================================================
                # NORMAL VIEW MODE
                # =================================================

                else:

                    # -------------------------
                    # Category
                    # -------------------------

                    st.write(
                        f"**Category:** "
                        f"{note.category.name}"
                    )

                    # -------------------------
                    # Content
                    # -------------------------

                    if note.content:

                        st.write(
                            note.content
                        )

                    # -------------------------
                    # Images
                    # -------------------------

                    if note.images:

                        st.write(
                            "**Attached Images:**"
                        )

                        for note_image in note.images:

                            if os.path.exists(
                                note_image.image_path
                            ):

                                st.image(
                                    note_image.image_path
                                )

                    # =================================================
                    # BUTTONS
                    # =================================================

                    col1, col2 = st.columns(2)

                    # -------------------------
                    # Edit Button
                    # -------------------------

                    with col1:

                        if st.button(
                            "✏️ Edit",
                            key=f"edit_button_{note.id}"
                        ):

                            st.session_state[
                                edit_key
                            ] = True

                            st.rerun()

                    # -------------------------
                    # Delete Button
                    # -------------------------

                    with col2:

                        if st.button(
                            "🗑️ Delete",
                            key=f"delete_button_{note.id}"
                        ):

                            # -------------------------
                            # Delete Images
                            # -------------------------

                            for note_image in note.images:

                                if os.path.exists(
                                    note_image.image_path
                                ):

                                    os.remove(
                                        note_image.image_path
                                    )

                            # -------------------------
                            # Delete Note
                            # -------------------------

                            db.delete(
                                note
                            )

                            db.commit()

                            st.success(
                                "Note deleted successfully!"
                            )

                            st.rerun()


finally:

    db.close()
