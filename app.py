import os
import csv
from flask import Flask, render_template, request, jsonify, session
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

app = Flask(__name__)

# CRITICAL: Flask needs a secret key to encrypt browser session data safely
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "super-secret-watch-boutique-key-123")

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

def load_watch_catalog(user_query=""):
    catalog_text = "Here is a filtered list of our available store inventory matching the request:\n"
    query_words = [w.strip().lower() for w in user_query.split() if len(w) > 2]
    match_count = 0
    
    try:
        with open('Luxury watch.csv', mode='r', encoding='utf-8-sig') as file:
            csv_reader = csv.DictReader(file)
            
            for row in csv_reader:
                clean_row = {k.strip().lower(): v for k, v in row.items()}
                row_content_string = " ".join(clean_row.values()).lower()
                
                is_match = False
                if query_words:
                    if any(word in row_content_string for word in query_words):
                        is_match = True
                else:
                    if match_count < 10:
                        is_match = True
                
                if is_match:
                    brand = clean_row.get('brand', 'N/A')
                    model = clean_row.get('model', 'N/A')
                    price = clean_row.get('price (usd)', clean_row.get('price', 'N/A'))
                    case_mat = clean_row.get('case material', 'N/A')
                    strap_mat = clean_row.get('strap material', 'N/A')
                    dial_color = clean_row.get('dial color', 'N/A')
                    crystal = clean_row.get('crystal material', 'N/A')
                    movement = clean_row.get('movement type', 'N/A')
                    power = clean_row.get('power reserve', 'N/A')
                    water = clean_row.get('water resistance', 'N/A')
                    diameter = clean_row.get('case diameter (mm)', 'N/A')
                    complications = clean_row.get('complications', 'N/A')

                    catalog_text += (
                        f"- Watch: {brand} {model} | Price: ${price} USD | "
                        f"Material: {case_mat} / {strap_mat} | Dial: {dial_color} | "
                        f"Specs: {movement}, {power}, WR {water}, {diameter}mm | Features: {complications}\n"
                    )
                    match_count += 1
                    
                    if match_count >= 15:
                        break
                        
    except FileNotFoundError:
        catalog_text += "Warning: Main Luxury watch.csv file not found inside directory.\n"
        
    if match_count == 0:
        return "We currently don't have exact inventory matches matching those terms. Offer alternatives."
        
    return catalog_text


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/get_response", methods=["POST"])
def get_response():
    user_data = request.get_json()
    user_message = user_data.get("message", "")
    
    if not user_message.strip():
        return jsonify({"response": "I didn't receive any text."})

    # 1. Initialize session chat history if it doesn't exist yet
    if 'chat_history' not in session:
        session['chat_history'] = []

    # 2. Add the current user message to the memory list array
    session['chat_history'].append({"role": "user", "content": user_message})

    # Pull matching catalog rows based on the user's input
    store_inventory = load_watch_catalog(user_message)

    system_instruction = (
        "You are an expert sales representative for an upscale luxury Watch Boutique.\n\n"
        "Your task is to consult customers politely and accurately using our live stock data.\n"
        "You can confidently answer questions regarding precise dimensions, complications, materials, and pricing.\n\n"
        f"{store_inventory}\n"
        "STRICT BUSINESS RULES:\n"
        "1. Treat pricing accurately. Do not offer discounts or negotiate prices.\n"
        "2. Do not invent details. Rely completely on the filtered specs listed above.\n"
        "3. Keep responses structured, professional, clear, and concise."
    )

    # 3. Build the Groq payload message list (System prompt + entire conversational history)
    groq_messages = [{"role": "system", "content": system_instruction}]
    groq_messages.extend(session['chat_history'])

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=groq_messages, # Sends the entire conversational log chain
            temperature=0.2, 
            max_tokens=400
        )
        
        if hasattr(completion, 'choices') and len(completion.choices) > 0:
            bot_reply = completion.choices[0].message.content
        else:
            bot_reply = "I encountered an unreadable response layout from my brain engine."

        # 4. Save the bot's response into the history logs memory
        session['chat_history'].append({"role": "assistant", "content": bot_reply})
        session.modified = True # Tells Flask explicitly to save the updated session values

    except Exception as e:
        print(f"Error handling connection: {e}")
        bot_reply = "I'm having a brief issue looking up our inventory specifications. Please ask again in a moment."

    return jsonify({"response": bot_reply})


# 5. Route to clear memory completely when a user resets the chat window
@app.route("/clear_chat", methods=["POST"])
def clear_chat():
    session.pop('chat_history', None)
    return jsonify({"status": "success"})


if __name__ == "__main__":
    app.run(debug=True)
