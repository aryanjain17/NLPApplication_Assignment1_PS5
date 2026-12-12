
from flask import Flask, render_template, request, jsonify
from spellchecker import SpellEngine
app = Flask(__name__)
engine = SpellEngine()

@app.route("/")
def home():
    return render_template("index.html")

@app.post("/check")
def check():
    payload = request.get_json(force=True)
    text = payload.get("text", "")
    strategy = payload.get("strategy", "kg")
    result = engine.correct_text(text, strategy=strategy)
    print("\nORIGINAL:", text)
    print("CORRECTED:", result["corrected_text"])
    for item in result["tokens"]:
        if item.get("candidates"):
            print(item["token"], "=>", item["candidates"][:3])
    return jsonify(result)

@app.post("/feedback")
def feedback():
    payload = request.get_json(force=True)
    print("USER FEEDBACK:", payload)
    return jsonify({"status": "recorded", "feedback": payload})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
