from flask import Flask, render_template, request, jsonify, session
import uuid

from chatbot import DietFitnessChatbot

app = Flask(__name__)
app.secret_key = "fitness-secret-key"

# Store chatbot per session
chatbots = {}


@app.route("/")
def home():
    return render_template("index.html")


# Reset session + chatbot
@app.route("/reset")
def reset():
    sid = session.get("id")

    if sid and sid in chatbots:
        del chatbots[sid]

    session.clear()
    return "", 204


@app.route("/chat", methods=["POST"])
def chat():

    # Create session id if first time
    if "id" not in session:
        session["id"] = str(uuid.uuid4())

    sid = session["id"]

    # Create chatbot for this session
    if sid not in chatbots:
        chatbots[sid] = DietFitnessChatbot()

    bot = chatbots[sid]

    data = request.get_json()
    user_msg = data.get("message", "")

    reply = bot.process_message(user_msg)

    return jsonify({"reply": reply})


if __name__ == "__main__":
    app.run(debug=True)