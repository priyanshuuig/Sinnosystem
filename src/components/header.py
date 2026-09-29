import streamlit as st


def header_home():
    logo_url = "https://skoolapp.com/wp-content/uploads/2018/03/website-attandence-features-page.png"
    st.markdown(f"""
    <div style="display: flex; align-items: center; justify-content: center; flex-direction: column; margin-bottom: 0rem; margin-top: 2rem;">
        <img src="{logo_url}" style="height: 300px;" />
        <h1 style='text-align: center; color: #E0E3FF;'>SINNO SYSTEM</h1>
    </div>
    """, 
    unsafe_allow_html=True)


def header_dashboard():
    logo_url = "https://skoolapp.com/wp-content/uploads/2018/03/website-attandence-features-page.png"
    st.markdown(f"""
    <div style="display: flex; align-items: center; background: #E0E3FF;">
        <div style="display: flex; align-items: center; gap: 0rem;">
            <img src="{logo_url}" style="height: 60px;" />
            <h2 style='text-align: center; color: #E0E3FF; margin: 0;'>SINNO SYSTEM</h2>
        </div>
    </div>
    """, 
    unsafe_allow_html=True)