# Luxury Watch Boutique AI Chatbot

A Flask-based web application featuring an AI assistant linked to a custom watch store inventory CSV file, powered by the Groq API.

## Evaluation Setup Instructions

1. **Extract/Clone the project folder** and open it in a terminal.
2. **Create a virtual environment** and activate it:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   ```
3. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Configure your API Key**:
   - Duplicate the `.env.example` file and rename it to `.env`.
   - Paste your personal **Groq API Key** next to `GROQ_API_KEY=`.
5. **Run the application**:
   - Execute `python app.py`.
   - Open `http://127.0.0.1:5000` in your web browser.
