import random
import json
import torch
import os
from dotenv import load_dotenv
import google.generativeai as genai
from model import NeuralNet
from nltk_utils import bag_of_words, tokenize
from models import ChatHistory, db, Order
from flask import current_app

load_dotenv()

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

with open('intents.json', 'r') as f:
    intents = json.load(f)

FILE = "data.pth"
data = torch.load(FILE)

input_size = data["input_size"]
hidden_size = data["hidden_size"]
output_size = data["output_size"]
all_words = data['all_words']
tags = data['tags']
model_state = data["model_state"]

model = NeuralNet(input_size, hidden_size, output_size).to(device)
model.load_state_dict(model_state)
model.eval()

bot_name = "E-comm Bot"

# Configure Gemini
gemini_api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=gemini_api_key)
gemini_model = genai.GenerativeModel('gemini-1.5-flash')

def get_order_status(user_id):
    """
    Fetches and formats the order status for a given user.
    """
    with current_app.app_context():
        orders = Order.query.filter_by(user_id=user_id).all()
        if not orders:
            return "You have no recent orders."

        response = "Here are your recent orders:\n"
        for order in orders:
            response += f"- **{order.product.name}**: Status: {order.status}, Ordered on: {order.order_date.strftime('%Y-%m-%d')}\n"
        return response

def get_gemini_response(msg, user_id):
    """
    Sends a query to the Gemini API and returns the response.
    """
    try:
        with current_app.app_context():
            history = ChatHistory.query.filter_by(user_id=user_id).order_by(ChatHistory.id.desc()).limit(5).all()
        
        conversation_history = ""
        for chat in reversed(history):
            conversation_history += f"User: {chat.message}\nBot: {chat.response}\n"

        prompt = (
            "You are an expert product recommendation assistant for an online electronics store. "
            "Your goal is to help users find the perfect product by asking clarifying questions one at a time. "
            "Once you have a general idea of their budget and primary use case, you should provide 2-3 specific product recommendations. "
            "Format the recommendations clearly with the product name in bold. "
            "If a user's request is broad (e.g., 'I need a laptop'), ask only one question to narrow down the options. "
            "When you ask a question, provide a list of options prefixed with an asterisk (*) so the user can click them. For example: "
            "What is your budget? * Under $500 * $500-$1000 * Over $1000\n\n"
            f"{conversation_history}"
            f"User: {msg}"
        )
        response = gemini_model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Error getting response from Gemini: {e}")
        return "I'm sorry, I'm having trouble connecting to my advanced knowledge base right now."

def get_response(msg, user_id):
    sentence = tokenize(msg)
    X = bag_of_words(sentence, all_words)
    X = X.reshape(1, X.shape[0])
    X = torch.from_numpy(X).to(device)

    output = model(X)
    _, predicted = torch.max(output, dim=1)

    tag = tags[predicted.item()]

    probs = torch.softmax(output, dim=1)
    prob = probs[0][predicted.item()]

    if prob.item() > 0.75:
        for intent in intents['intents']:
            if tag == intent["tag"]:
                if tag == 'order_status':
                    return get_order_status(user_id)
                elif tag == 'terms':
                    return "You can find our terms and conditions here: <a href='/terms'>Terms and Conditions</a>"
                elif intent['responses']:
                    return random.choice(intent['responses'])
    
    # If confidence is low, fall back to Gemini
    return get_gemini_response(msg, user_id)

if __name__ == "__main__":
    print("Let's chat! (type 'quit' to exit)")
    while True:
        sentence = input("You: ")
        if sentence == "quit":
            break

        resp = get_response(sentence, 1) # Default to user 1 for command-line testing
        print(resp)
