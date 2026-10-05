import streamlit as st
from src.ui.base_layout import style_background_dashboard , style_base_layout
from src.components.header import header_dashboard

from src.database.db import check_teacher_exists, create_teacher, teacher_login, get_teacher_subjects , get_attendance_for_teacher , get_attendance_for_subject, update_attendance_for_date

from src.components.dialog_create_subject import create_subject_dialog
from src.components.subject_card import subject_card
from src.components.dialog_share_subject import share_subject_dialog
from src.components.dialog_add_photo import add_photos_dialog
from src.components.dialog_attendance_results import attendance_result_dialog

from src.pipelines.face_pipeline import predict_attendance

import numpy as np

from datetime import datetime

import pandas as pd

from datetime import datetime, date

from src.database.config import supabase

def teacher_screen():


   
    style_background_dashboard()
    style_base_layout()

    
    if "teacher_data" in st.session_state:
          teacher_dashboard()
    elif 'teacher_login_type' not in st.session_state or st.session_state.teacher_login_type=='login':
        teacher_screen_login()
    elif st.session_state.teacher_login_type=='register':
        teacher_screen_register()



    
def teacher_dashboard():
    teacher_data = st.session_state.teacher_data
    c1, c2 = st.columns(2, vertical_alignment='center', gap="xxlarge")
    with c1:
            header_dashboard()
    with c2:
            st.header(f"""Welcome, {teacher_data['name']}""")
            if  st.button("Logout", type="secondary", key="loginbackbtn"):
                        st.session_state['is_logged_in'] = False
                        del st.session_state.teacher_data 
                        st.rerun()


    st.space()


    if "current_teacher_tab" not in st.session_state:
        st.session_state.current_teacher_tab = 'take_attendance'
    tab1, tab2, tab3 = st.columns(3)



    tab1, tab2, tab3 = st.columns(3)

    with tab1:
        type1 = "primary" if st.session_state.current_teacher_tab == 'take_attendance' else "tertiary"
        if st.button('Take Attendance',type=type1, width='stretch', icon=':material/ar_on_you:'):
            st.session_state.current_teacher_tab = 'take_attendance'
            st.rerun()

    with tab2:
        type2 = "primary" if st.session_state.current_teacher_tab == 'manage_subjects' else "tertiary"
        if st.button('Manage Subjects', type=type2, width='stretch', icon=':material/book_ribbon:'):
            st.session_state.current_teacher_tab = 'manage_subjects'
            st.rerun()

    with tab3:
        type3 = "primary" if st.session_state.current_teacher_tab == 'attendance_records' else "tertiary"
        if st.button('Attendance Records',type=type3, width='stretch', icon=':material/cards_stack:'):
            st.session_state.current_teacher_tab = 'attendance_records'
            st.rerun()

    
    st.divider()

    if st.session_state.current_teacher_tab == "take_attendance":
        teacher_tab_take_attendance()
    if st.session_state.current_teacher_tab == "manage_subjects":
        teacher_tab_manage_subjects()
    if st.session_state.current_teacher_tab == "attendance_records":
        teacher_tab_attendance_records()



def teacher_tab_take_attendance():
    teacher_id = st.session_state.teacher_data['teacher_id']
    st.header('Take AI Attendance')

    if 'attendance_images' not in st.session_state:
        st.session_state.attendance_images = []

    subjects = get_teacher_subjects(teacher_id)

    if not subjects:
        st.warning('You havent created any subjects yet! Please create one to begin!')
        return

    subject_options = {f"{s['name']} - {s['subject_code']}": s['subject_id'] for s in subjects}

    col1, col2, col3 = st.columns([2, 1, 1], vertical_alignment='bottom')

    with col1:
        selected_subject_label = st.selectbox('Select Subject', options=list(subject_options.keys()))

    with col2:
        attendance_date = st.date_input('Attendance Date', value=date.today())

    with col3:
        if st.button('Add Photos', type='primary', icon=':material/photo_prints:', width='stretch'):
            add_photos_dialog()

    selected_subject_id = subject_options[selected_subject_label]

    st.divider()

    if st.session_state.attendance_images:
        st.header('Added Photos')
        gallery_cols = st.columns(4)

        for idx, img in enumerate(st.session_state.attendance_images):
            with gallery_cols[idx % 4]:
                st.image(img, width='stretch', caption=f'Photo {idx+1}')

    has_photos = bool(st.session_state.attendance_images)
    c1, c2, = st.columns(2)

    with c1:
        if st.button('Clear all photos', width='stretch', type='tertiary', icon=':material/delete:', disabled=not has_photos):
            st.session_state.attendance_images = []
            st.rerun()

    with c2:
        if st.button('Run Face Analysis', width='stretch', type='secondary', icon=':material/analytics:', disabled=not has_photos):
            with st.spinner('Deep scanning classroom photos...'):
                all_detected_ids = {}

                for idx, img in enumerate(st.session_state.attendance_images):
                    img_np = np.array(img.convert('RGB'))
                    detected, _, _ = predict_attendance(img_np)

                    if detected:
                        for sid in detected.keys():
                            student_id = int(sid)
                            all_detected_ids.setdefault(student_id, []).append(f"Photo {idx+1}")

                enrolled_res = supabase.table('subject_students').select("*, students(*)").eq('subject_id', selected_subject_id).execute()
                enrolled_students = enrolled_res.data

                if not enrolled_students:
                    st.warning('No students enrolled in this course')
                else:
                    results, attendance_to_log = [], []

                    current_timestamp = datetime.combine(attendance_date, datetime.now().time()).strftime("%Y-%m-%dT%H:%M:%S")

                    for node in enrolled_students:
                        student = node['students']
                        sources = all_detected_ids.get(int(student['student_id']), [])
                        is_present = len(sources) > 0

                        results.append({
                            "Name": student['name'],
                            "ID": student['student_id'],
                            "Source": ", ".join(sources) if is_present else "-",
                            "Status": "✅ Present" if is_present else "❌ Absent"
                        })

                        attendance_to_log.append({
                            'student_id': student['student_id'],
                            'subject_id': selected_subject_id,
                            'attendance_date': attendance_date.isoformat(),
                            'timestamp': current_timestamp,
                            'is_present': bool(is_present)
                        })

                    attendance_result_dialog(pd.DataFrame(results), attendance_to_log)




def teacher_tab_manage_subjects():

    teacher_id = st.session_state.teacher_data['teacher_id']

    col1, col2 = st.columns(2)

    with col1:
        st.header('Manage Subjects', width='stretch')

    with col2:
        if st.button('Create New Subject', width='stretch'):
            create_subject_dialog(teacher_id)

    # LIST all SUBJECTS
    subjects = get_teacher_subjects(teacher_id)

    if subjects:
        for sub in subjects:

            stats = [
                ("🫂", "Students", sub['total_students']),
                ("🕰️", "Classes", sub['total_classes']),
            ]

            subject_card(
                name=sub['name'],
                code=sub['subject_code'],
                section=sub['section'],
                stats=stats,
            )

            if st.button(
                f"Share Code: {sub['name']}",
                key=f"share_{sub['subject_code']}",
                icon=":material/share:"
            ):
                share_subject_dialog(
                    sub['name'],
                    sub['subject_code']
                )

            st.space()

    else:
        st.info("NO SUBJECTS FOUND. CREATE ONE ABOVE")



def teacher_tab_attendance_records():

    teacher_id = st.session_state.teacher_data['teacher_id']

    st.header("Manage Attendance")

    # -----------------------------------------
    # GET TEACHER SUBJECTS
    # -----------------------------------------

    subjects = get_teacher_subjects(teacher_id)

    if not subjects:
        st.info("You haven't created any subjects yet.")
        return

    subject_options = {
        f"{s['name']} - {s['subject_code']}": s['subject_id']
        for s in subjects
    }

    selected_subject_label = st.selectbox(
        "Select Subject",
        options=list(subject_options.keys()),
        key="manage_attendance_subject"
    )

    selected_subject_id = subject_options[selected_subject_label]

    st.divider()

    # -----------------------------------------
    # GET ATTENDANCE
    # -----------------------------------------

    enrolled_students, attendance_records = (
        get_attendance_for_subject(selected_subject_id)
    )

    if not enrolled_students:
        st.info("No students are enrolled in this subject.")
        return

    # -----------------------------------------
    # CREATE STUDENT DICTIONARY
    # -----------------------------------------

    students = {}

    for node in enrolled_students:

        student = node.get("students")

        if student:
            student_id = int(student["student_id"])

            students[student_id] = {
                "Student ID": student_id,
                "Student": student["name"]
            }

    # -----------------------------------------
    # CREATE ATTENDANCE DATA
    # -----------------------------------------

    attendance_data = []

    for record in attendance_records:

        student_id = int(record["student_id"])

        if student_id not in students:
            continue

        attendance_date = record.get("attendance_date")

        if not attendance_date:
            continue

        # Supabase may return DATE as a string or date object
        if isinstance(attendance_date, str):
            try:
                attendance_date = datetime.strptime(
                    attendance_date,
                    "%Y-%m-%d"
                ).date()
            except ValueError:
                continue

        attendance_data.append({
            "student_id": student_id,
            "date": attendance_date,
            "status": "P" if record["is_present"] else "A"
        })
    # -----------------------------------------
    # ATTENDANCE TABLE
    # -----------------------------------------

    if attendance_data:

        df = pd.DataFrame(attendance_data)

        # Prevent duplicate display records
        df = df.drop_duplicates(
            subset=["student_id", "date"],
            keep="last"
        )

        # Create date-wise matrix
        attendance_matrix = df.pivot(
            index="student_id",
            columns="date",
            values="status"
        )

        # Add all enrolled students
        student_df = pd.DataFrame(
            list(students.values())
        )

        student_df["Student ID"] = (
            student_df["Student ID"].astype(int)
        )

        attendance_matrix.index = (
            attendance_matrix.index.astype(int)
        )

        attendance_matrix = student_df.merge(
            attendance_matrix,
            left_on="Student ID",
            right_index=True,
            how="left"
        )

        # -----------------------------------------
        # DATE COLUMNS
        # -----------------------------------------

        fixed_columns = [
            "Student ID",
            "Student"
        ]

        date_columns = [
            col
            for col in attendance_matrix.columns
            if col not in fixed_columns
        ]

        date_columns = sorted(date_columns)

        # Format date headers
        rename_dates = {}

        for date_column in date_columns:

            if hasattr(date_column, "strftime"):
                rename_dates[date_column] = date_column.strftime("%d %b")

            else:
                try:
                    rename_dates[date_column] = datetime.strptime(
                        str(date_column),
                        "%Y-%m-%d"
                    ).strftime("%d %b")
                except ValueError:
                    rename_dates[date_column] = str(date_column)

        attendance_matrix = attendance_matrix.rename(
            columns=rename_dates
        )

        display_date_columns = [
            rename_dates.get(
                date,
                date
            )
            for date in date_columns
        ]

        # -----------------------------------------
        # ATTENDANCE %
        # -----------------------------------------

        def calculate_percentage(row):

            present = (row == "P").sum()
            total = ((row == "P") | (row == "A")).sum()

            if total == 0:
                return 0

            return round(
                (present / total) * 100,
                1
            )

        attendance_matrix["%"] = (
            attendance_matrix[
                display_date_columns
            ]
            .apply(
                calculate_percentage,
                axis=1
            )
            .astype(str)
            + "%"
        )

        # -----------------------------------------
        # DISPLAY TABLE
        # -----------------------------------------

        final_columns = (
            ["Student ID", "Student"]
            + display_date_columns
            + ["%"]
        )

        display_df = attendance_matrix[
            final_columns
        ]

        st.dataframe(
            display_df,
            width="stretch",
            hide_index=True
        )

    else:

        st.info(
            "No attendance has been recorded "
            "for this subject yet."
        )

    # =========================================
    # MANUAL ATTENDANCE CORRECTION
    # =========================================

    st.divider()

    st.subheader("✏️ Correct Attendance")

    # -----------------------------------------
    # GET AVAILABLE DATES
    # -----------------------------------------

    available_dates = []

    for record in attendance_records:

        attendance_date = record.get(
            "attendance_date"
        )

        if attendance_date:

            try:

                if isinstance(
                    attendance_date,
                    str
                ):
                    record_date = datetime.strptime(
                        attendance_date,
                        "%Y-%m-%d"
                    ).date()

                else:
                    record_date = attendance_date

                if record_date not in available_dates:
                    available_dates.append(
                        record_date
                    )

            except ValueError:
                pass

    available_dates = sorted(
        available_dates
    )

    if not available_dates:

        st.info(
            "No attendance dates available "
            "for correction."
        )

        return

    # -----------------------------------------
    # SELECT DATE
    # -----------------------------------------

    selected_date = st.selectbox(
        "Select Date to Correct",
        options=available_dates,
        format_func=lambda d: d.strftime(
            "%d %B %Y"
        ),
        key="attendance_correction_date"
    )

    # -----------------------------------------
    # GET EXISTING ATTENDANCE
    # -----------------------------------------

    date_records = {}

    for record in attendance_records:

        attendance_date = record.get(
            "attendance_date"
        )

        if not attendance_date:
            continue

        try:

            if isinstance(
                attendance_date,
                str
            ):
                record_date = datetime.strptime(
                    attendance_date,
                    "%Y-%m-%d"
                ).date()

            else:
                record_date = attendance_date

        except ValueError:
            continue

        if record_date == selected_date:

            student_id = int(
                record["student_id"]
            )

            date_records[student_id] = bool(
                record["is_present"]
            )

    # -----------------------------------------
    # CREATE EDITOR DATA
    # -----------------------------------------

    editor_data = []

    for student_id, student in students.items():

        is_present = date_records.get(
            student_id,
            False
        )

        editor_data.append({
            "Student ID": student_id,
            "Student": student["Student"],
            "Attendance": (
                "P"
                if is_present
                else "A"
            )
        })

    editor_df = pd.DataFrame(
        editor_data
    )

    # -----------------------------------------
    # EDITOR
    # -----------------------------------------

    edited_df = st.data_editor(
        editor_df,
        width="stretch",
        hide_index=True,
        disabled=[
            "Student ID",
            "Student"
        ],
        column_config={
            "Attendance":
                st.column_config.SelectboxColumn(
                    "Attendance",
                    options=["P", "A"],
                    required=True
                )
        },
        key="attendance_correction_editor"
    )

    # -----------------------------------------
    # SAVE CHANGES
    # -----------------------------------------

    if st.button(
        "Save Attendance Changes",
        type="primary",
        icon=":material/save:",
        key="save_attendance_changes"
    ):

        updated_records = []

        for _, row in edited_df.iterrows():

            updated_records.append({
                "student_id": int(
                    row["Student ID"]
                ),
                "is_present": (
                    row["Attendance"] == "P"
                )
            })

        try:

            update_attendance_for_date(
                selected_subject_id,
                selected_date,
                updated_records
            )

            st.success(
                f"Attendance for "
                f"{selected_date.strftime('%d %B %Y')} "
                f"updated successfully!"
            )

            st.rerun()

        except Exception as e:

            st.error(
                "Failed to update attendance."
            )

            st.exception(e)






def login_teacher(username, password):

      

      if not username or not password:
            return False

      teacher = teacher_login(username, password)

      if teacher:
        st.session_state.user_role = 'teacher'
        st.session_state.teacher_data = teacher
        st.session_state.is_logged_in = True
        return True 


      return False
def teacher_screen_login():
    c1, c2 = st.columns(2, vertical_alignment='center', gap="xxlarge")
    with c1:
            header_dashboard()
    with c2:
            if  st.button("Go back to home", type="secondary", key="loginbackbtn"):
                        st.session_state['login_type'] = None
                        st.rerun()
            
    st.space()
    st.header("login using password", text_alignment="center") 
    st.space() 
    st.space()
    st.space()

    teacher_username = st.text_input("Username", placeholder="Enter your username")


    teacher_password = st.text_input("Password", type="password", placeholder="Enter your password")



    st.divider()

    btncl1, btncl2 = st.columns(2, gap="large")

    with btncl1:
           if st.button("Login", width="stretch"):
                 if login_teacher(teacher_username, teacher_password):
                       teacher_name = st.session_state.teacher_data['name']

                       st.toast(f"Welcome back, {teacher_name}! 👋")
                       import time
                       time.sleep(1)
                       st.rerun()
                 else:
                       st.error("Invalid username and password")


                       
    with btncl2:
        if       st.button("Register instead", type="secondary", width="stretch"):
              st.session_state.teacher_login_type='register'

    

def register_teacher(teacher_username, teacher_name, teacher_password, teacher_confirm_password):
    if not teacher_username or not teacher_name or not teacher_password:
            return False, "all field are required!"
    if check_teacher_exists(teacher_username):
            return False, "username lready exist"
    if teacher_password != teacher_confirm_password:
            return False, "password doesn't match"

      
    try:
        create_teacher(teacher_username, teacher_password, teacher_name)
        return True, "successfully created!, login now"
    except Exception as e:
        return False, f"Error: {e}"
      


def teacher_screen_register():
    c1, c2 = st.columns(2, vertical_alignment='center', gap="xxlarge")
    with c1:
             header_dashboard()
    with c2:
        if  st.button("Go back to home", type="secondary", key="loginbackbtn"):
            st.session_state['login_type'] = None
            st.rerun()


    st.header("Teacher Registration", text_alignment="center") 

    st.space()
    st.space()

    teacher_username = st.text_input("Username", placeholder="Enter your username")

    teacher_name = st.text_input("Name", placeholder="Enter your name")

    teacher_password = st.text_input("Password", type="password", placeholder="Enter your password")

    teacher_confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
    
    st.divider()

    btncl1, btncl2 = st.columns(2, gap="large")
    with btncl1:
        if  st.button("Register now", width="stretch"):
              success, message = register_teacher(teacher_username, teacher_name, teacher_password, teacher_confirm_password)
              if success:
                 st.success(message)
                 import time
                 time.sleep(2)
                 st.session_state.teacher_login_type = "login"
                 st.rerun()
              else:
                st.error(message)




    with btncl2:
        if   st.button("login Instead", type="secondary", width="stretch"):
                st.session_state.teacher_login_type='login'




