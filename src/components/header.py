import streamlit as st


def header_home():
    logo_url = "https://skoolapp.com/wp-content/uploads/2018/03/website-attandence-features-page.png"
    st.markdown(f"""
    <div style="display: flex; align-items: center; justify-content: center; flex-direction: column; margin-bottom: 0rem; margin-top: 2 rem;">
        <img src="{logo_url}" style="height: 300px;" />
        <h1 style='text-align: center; color: E0E3FF;'>SINNO SYSTEM</h1>
    </div>


    """, 
    
    
    unsafe_allow_html=True)