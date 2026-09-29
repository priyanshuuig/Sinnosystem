import streamlit as st  

def style_background_home():    
    st.markdown(
        """
        <style>
        .stApp {
            background: #9C1FD6 !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )


def style_background_dashboard():    
    st.markdown(
        """
        <style>
        .stApp {
            background: #E0E3FF !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )


def style_base_layout():    
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Ultra&display=swap');
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@100..900&display=swap');

        /* Hide Top Bar of Streamlit */
        #MainMenu, footer, header {visibility: hidden;}

        .block-container {padding-top: 1.5rem !important;}

        h1 {
            font-family: 'Ultra', sans-serif !important;
            font-size: 3.5rem !important;
            line-height: 1.2 !important;
            margin-bottom: 0rem !important;
            color: #E0E3FF !important;
            text-align: center !important;
            transform: translateX(3rem) !important;
        }

        h2 {
            font-family: 'Ultra', sans-serif !important;
            font-size: 1rem !important;
            line-height: 1 !important;
            margin-bottom: 0rem !important;
            color: #9C1FD6 !important;
            text-align: center !important;
            
        }

        h3, h4, p {
            font-family: 'Outfit', sans-serif !important; 
        }

        button {
            border-radius: 2.5rem !important; 
            background-color: #9C1FD6 !important;
            color: white !important;
            padding: 10px 20px !important;
            border: none !important;
            transition: transform 0.25s ease-in-out !important;
        }

        button[kind="secondary"] {
            border-radius: 2.5rem !important; 
            background-color: #A855F7 !important;
            color: white !important;
            padding: 10px 20px !important;
            border: none !important;
            transition: transform 0.25s ease-in-out !important;
        }

        button[kind="tertiary"] {
            border-radius: 2.5rem !important; 
            background-color: #ea27d2 !important;
            color: white !important;
            padding: 10px 20px !important;
            border: none !important;
            transition: transform 0.25s ease-in-out !important;
        }

        button:hover {
            transform: scale(1.05) !important;
        }

        div[data-testid="stHorizontalBlock"] {
            display: flex !important;
            justify-content: center !important;
            gap: 5rem !important;
        }

        div[data-testid="stColumn"] {
            flex: 0 0 auto !important;
            width: auto !important;
        }

        div[data-testid="stColumn"] {
            padding-top: 0rem !important;
            padding-bottom: 0rem !important;
        }
        div[data-testid="stVerticalBlock"] {
            gap: 0.5rem !important;
        }   

        </style>
        """,
        unsafe_allow_html=True
    )