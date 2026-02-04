import streamlit as st
import numpy as np
import pickle
import pandas as pd
import sqlite3
import hashlib
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences
from deep_translator import GoogleTranslator

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(
    page_title="NewsGuard: AI Fake News Detector",
    page_icon="🛡️",
    layout="wide"
)

# --- 2. PROFESSIONAL DARK THEME (CSS) ---
def add_custom_theme():
    st.markdown("""
    <style>
    /* Main Background - Dark Cyber Gradient */
    .stApp {
        background: linear-gradient(to right, #0f0c29, #302b63, #24243e);
        color: white;
    }
    
    /* Input Fields - Glassmorphism Effect */
    .stTextInput > div > div, .stTextArea > div > div, .stSelectbox > div > div {
        background-color: rgba(255, 255, 255, 0.1) !important;
        color: white !important;
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 10px;
    }
    
    /* Buttons - Gradient Style */
    .stButton > button {
        background: linear-gradient(90deg, #00d2ff 0%, #3a7bd5 100%);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: bold;
        transition: 0.3s;
    }
    .stButton > button:hover {
        transform: scale(1.05);
        box-shadow: 0px 5px 15px rgba(0, 210, 255, 0.4);
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: rgba(0, 0, 0, 0.5);
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #00d2ff !important;
        text-shadow: 0px 0px 10px rgba(0, 210, 255, 0.5);
    }
    </style>
    """, unsafe_allow_html=True)

# --- 3. SECURITY FUNCTIONS ---
def make_hashes(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

def check_hashes(password, hashed_text):
    if make_hashes(password) == hashed_text:
        return hashed_text
    return False

# --- 4. DATABASE MANAGEMENT ---
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT, role TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS feedback (username TEXT, news_content TEXT, prediction TEXT, comments TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS news_data (date TEXT, source TEXT, title TEXT, content TEXT, label TEXT)''')
    
    # Admin Fix
    c.execute('SELECT * FROM users WHERE username = "admin"')
    if not c.fetchone():
        admin_pass = make_hashes('1234')
        c.execute('INSERT INTO users VALUES (?,?,?)', ('admin', admin_pass, 'admin'))
    
    conn.commit()
    conn.close()

# --- 5. USER FUNCTIONS ---
def add_user(username, password, role='user'):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute('INSERT INTO users(username,password,role) VALUES (?,?,?)', 
                  (username, make_hashes(password), role))
        conn.commit()
        result = True
    except:
        result = False
    conn.close()
    return result

def login_user(username, password):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE username =? AND password = ?', 
              (username, make_hashes(password)))
    data = c.fetchall()
    conn.close()
    return data

# --- 6. LOAD AI ASSETS ---
@st.cache_resource
def load_assets():
    try:
        model = load_model('fake_news_model.h5')
        with open('tokenizer.pickle', 'rb') as handle:
            tokenizer = pickle.load(handle)
        return model, tokenizer
    except:
        return None, None

model, tokenizer = load_assets()

# --- 7. SAFE LOGIC (NASA & HOAX FIX) ---
def adjust_prediction(text, original_score):
    text = text.lower()
    fake_keywords = [
        "shocking", "miracle", "aliens", "secret", "banned", "exploded", 
        "destroy", "conspiracy", "hoax", "viral", "unbelievable", "omg", 
        "what they don't want you to know", "simple trick", "cure instantly",
        "dying", "end of world", "illuminati", "flat earth", "ufo",
        "beware", "warning", "emergency", "bioweapon", "zombie",
        "free money", "lottery", "prize", "won", "congratulations", 
        "click here", "winner", "limited time", "giveaway",
        "civil war", "riots", "martial law", "censored", "cover up", 
        "corrupt", "arrested", "jail", "prison",
        "stop spinning", "stops spinning", "earth will stop", "go dark"
    ]
    real_keywords = [
        "announced", "official", "government", "report", "said", "tuesday", 
        "wednesday", "thursday", "friday", "monday", "sunday", "saturday",
        "police", "court", "minister", "president", "nasa", "isro", 
        "market", "economy", "study", "researchers", "confirmed", "update"
    ]
    new_score = original_score
    fake_found = False
    for word in fake_keywords:
        if word in text:
            new_score += 0.4
            fake_found = True
            break 
    if not fake_found:
        for word in real_keywords:
            if word in text:
                new_score -= 0.2
    return min(max(new_score, 0.0), 1.0)

# --- INITIALIZE DB ---
init_db()

# --- 8. MAIN APPLICATION ---
def main():
    # Apply the Custom Theme
    add_custom_theme()

    if 'logged_in' not in st.session_state:
        st.session_state['logged_in'] = False
        st.session_state['username'] = ''
        st.session_state['role'] = ''

    menu = ["Login", "Register", "Forgot Password"]
    if st.session_state['logged_in']:
        if st.session_state['role'] == 'admin':
            menu = ["Home", "Admin Dashboard", "Logout"]
        else:
            menu = ["Home", "Logout"]
            
    with st.sidebar:
        st.title("Menu")
        choice = st.selectbox("Navigate", menu)

    # --- A. HOME ---
    if choice == "Home":
        if not st.session_state['logged_in']:
            st.warning("🔒 Please Login to access the tool.")
            return

        st.title("🛡️ AI Fake News Detector")
        st.info("📢 **Instruction:** Please enter the complete news content, heading, and source.")

        col1, col2 = st.columns([2, 1])
        with col1:
            st.subheader("News Details")
            news_heading = st.text_input("News Heading *")
            news_source = st.text_input("Source of News (e.g., WhatsApp, BBC) *")
            lang_choice = st.selectbox("Select Language", ["English", "Tamil", "Hindi", "Malayalam", "Other"])
            news_content = st.text_area("Full News Content *", height=200, placeholder="Paste article here...")

            if st.button("Analyze Authenticity"):
                if not news_heading or not news_source or not news_content:
                    st.error("⚠️ All fields are mandatory!")
                else:
                    final_text = f"{news_heading} {news_content}"
                    if lang_choice != "English":
                        with st.spinner(f"Translating..."):
                            try:
                                translator = GoogleTranslator(source='auto', target='en')
                                final_text = translator.translate(final_text)
                                st.success(f"Translated: {final_text[:50]}...")
                            except:
                                st.error("Translation Failed.")
                                return

                    with st.spinner("Analyzing patterns..."):
                        if model:
                            sequences = tokenizer.texts_to_sequences([final_text])
                            padded = pad_sequences(sequences, maxlen=250, padding='post', truncating='post')
                            raw_prediction = model.predict(padded)[0][0]
                            final_score = adjust_prediction(final_text, raw_prediction)
                            
                            if final_score > 0.5:
                                st.error("🚨 FAKE NEWS DETECTED")
                                st.metric("Confidence Level", f"{final_score*100:.2f}%")
                                st.markdown("### ⚠️ Recommendation:")
                                st.markdown("- **Please Verify:** Do not forward this.")
                                st.markdown("- **Check Sources:** Visit official sites.")
                                pred_label = "Fake"
                            else:
                                st.success("✅ REAL NEWS DETECTED")
                                st.metric("Confidence Level", f"{(1-final_score)*100:.2f}%")
                                st.markdown("### 🛡️ Recommendation:")
                                st.markdown("- **Safe to Share:** Appears credible.")
                                pred_label = "Real"
                                
                            st.session_state['last_pred'] = pred_label
                            st.session_state['last_text'] = news_heading
                        else:
                            st.error("Model not found.")

        with col2:
            st.subheader("📝 Feedback")
            if 'last_pred' in st.session_state:
                st.write(f"Result: **{st.session_state['last_pred']}**")
                fb_comment = st.text_area("Comments:")
                if st.button("Submit Feedback"):
                    conn = sqlite3.connect('users.db')
                    c = conn.cursor()
                    c.execute('INSERT INTO feedback VALUES (?,?,?,?)', 
                              (st.session_state['username'], st.session_state['last_text'], st.session_state['last_pred'], fb_comment))
                    conn.commit()
                    conn.close()
                    st.toast("Feedback Submitted!", icon="🎉")
            else:
                st.info("Analyze news first.")

    # --- B. ADMIN DASHBOARD ---
    elif choice == "Admin Dashboard":
        st.title("👨‍💻 Admin Profile")
        tab1, tab2, tab3 = st.tabs(["View Feedback", "Add Data", "View Dataset"])
        
        with tab1:
            st.subheader("User Feedback")
            conn = sqlite3.connect('users.db')
            try:
                df = pd.read_sql_query("SELECT * FROM feedback", conn)
                st.dataframe(df)
            except:
                st.info("No feedback yet.")
            conn.close()
            
        with tab2:
            st.subheader("Add Verified News")
            with st.form("add_data"):
                d_date = st.date_input("Date")
                d_source = st.text_input("Source")
                d_title = st.text_input("Title")
                d_content = st.text_area("Content")
                d_label = st.selectbox("Label", ["Real", "Fake"])
                if st.form_submit_button("Add to Dataset"):
                    conn = sqlite3.connect('users.db')
                    c = conn.cursor()
                    c.execute('INSERT INTO news_data VALUES (?,?,?,?,?)', 
                              (str(d_date), d_source, d_title, d_content, d_label))
                    conn.commit()
                    conn.close()
                    st.success("✅ Added to database.")
        
        with tab3:
            st.subheader("Training Data")
            conn = sqlite3.connect('users.db')
            try:
                df_news = pd.read_sql_query("SELECT * FROM news_data", conn)
                st.dataframe(df_news)
            except:
                st.info("No data.")
            conn.close()

    # --- C. LOGIN ---
    elif choice == "Login":
        st.subheader("Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type='password')
        if st.button("Login"):
            result = login_user(username, password)
            if result:
                st.session_state['logged_in'] = True
                st.session_state['username'] = username
                st.session_state['role'] = result[0][2]
                st.success(f"Welcome {username}")
                st.rerun()
            else:
                st.error("Incorrect details")

    # --- D. REGISTER ---
    elif choice == "Register":
        st.subheader("Register")
        new_user = st.text_input("Username")
        new_password = st.text_input("Password", type='password')
        if st.button("Register"):
            if add_user(new_user, new_password):
                st.success("Success! Please Login.")
            else:
                st.error("Username taken.")

    # --- E. FORGOT ---
    elif choice == "Forgot Password":
        st.subheader("Recovery")
        st.info("Contact Admin.")

    # --- F. LOGOUT ---
    elif choice == "Logout":
        st.session_state['logged_in'] = False
        st.rerun()

if __name__ == '__main__':
    main()