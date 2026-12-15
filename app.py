import os
from flask import Flask, render_template, request
from google import genai
from google.genai.errors import APIError

app = Flask(__name__)
client = genai.Client()

@app.route("/", methods=["GET", "POST"])
def index():
    cv_result = None
    user_input = ""
    error_message = None

    if request.method == "POST":
        user_input = request.form.get("user_input", "").strip()
        if user_input:
            prompt = (
                "Du är en professionell svensk CV-skribent och karriärcoach. "
                "Skapa ett välstrukturerat, stilrent och säljande CV-utkast på svenska utifrån följande information. "
                "VIKTIGT: Börja DIREKT med namnrubriken (# [Ditt Namn]) utan någon inledande kommentar, hälsning eller avslutande förklaring. "
                "Använd tydliga rubriker (##) för Sammanfattning, Arbetslivserfarenhet, Utbildning och Kompetenser, samt punktlistor med konkreta meriter.\n\n"
                f"Användarens information:\n{user_input}"
            )
            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt,
                )
                cv_result = response.text
            except APIError as e:
                if getattr(e, "code", None) == 503:
                    error_message = "AI-tjänsten är tillfälligt överbelastad (503). Vänta några sekunder och försök igen."
                else:
                    error_message = f"Ett API-fel uppstod: {e}"
            except Exception as e:
                error_message = f"Ett oväntat fel uppstod: {e}"

    return render_template(
        "index.html",
        cv_result=cv_result,
        user_input=user_input,
        error_message=error_message,
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
