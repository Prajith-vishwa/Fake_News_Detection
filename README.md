# Fake_News_Detection


# 🛡️ NewsGuard: AI-Powered Fake News Detection System

**NewsGuard** is a secure, multilingual web application designed to detect fake news using a Hybrid AI approach. It combines Deep Learning (LSTM) with a logic-based "Safety Net" to accurately classify news as **REAL** or **FAKE**.

This project features a professional "Dark Cyber" theme, a secure Admin Dashboard, and a feedback loop for continuous improvement.

## 🚀 Key Features

* **Hybrid AI Engine:** Uses a trained LSTM model (`fake_news_model.h5`) combined with a keyword-based logic system to catch specific hoaxes.
* **Multilingual Support:** automatically translates news from **Tamil, Hindi, Malayalam**, and other languages to English using `deep_translator`.
* **Secure Authentication:**
    * **SHA-256 Hashing** for password security.
    * Role-based access control (Admin vs. User).
    * **SQLite Database** (`users.db`) for persistent storage.
* **Admin Dashboard:**
    * **View Feedback:** Admins can see user comments on predictions.
    * **Add Dataset:** Admins can add new, verified news to the database for future training.
* **Modern UI:** A custom CSS "Dark Cyber" theme with glassmorphism effects for a professional look.

## 🛠️ Tech Stack

* **Frontend:** Streamlit, Custom CSS
* **Backend Logic:** Python 3.x
* **AI/ML:** TensorFlow, Keras, NumPy, Pickle
* **Database:** SQLite3 (Built-in)
* **Utilities:** Pandas, Hashlib, Deep Translator

## 📂 Project Structure

```bash
NewsGuard/
│
├── app.py                 # Main Application Code (The code you provided)
├── fake_news_model.h5     # Trained Deep Learning Model
├── tokenizer.pickle       # Text Tokenizer for the Model
├── users.db               # Database (Created automatically on first run)
├── requirements.txt       # List of libraries to install
└── README.md              # Project Documentation
