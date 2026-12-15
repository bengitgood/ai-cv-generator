from flask import Flask, render_template, request
from google import genai
from google.genai.errors import APIError

app = Flask(__name__)
client = genai.Client()

@app.route("/", methods=["GET", "POST"])
def index():
    cv_text = ""
    info = ""
    error_msg = ""

    if request.method == "POST":
        info = request.form.get("info", "").strip()
        if info:
            prompt = (
                "Skapa ett kort och tydligt CV-utkast (sammanfattning och punktlistor) "
                f"baserat på detta underlag: {info}"
            )
            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt,
                )
                cv_text = response.text
            except APIError as e:
                error_msg = f"AI-tjänsten är tillfälligt upptagen ({e.code}). Försök igen om en stund."

    return render_template("index.html", cv_text=cv_text, info=info, error_msg=error_msg)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
