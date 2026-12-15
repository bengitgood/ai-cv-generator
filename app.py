import os
import time
from flask import Flask, render_template, request
from google import genai
from google.genai.errors import APIError

app = Flask(__name__)
client = genai.Client()

MODEL_NAME = "gemini-3.5-flash-lite"


def generate_cv_with_retry(prompt: str, max_attempts: int = 3) -> str:
    last_error = None
    for attempt in range(1, max_attempts + 1):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )
            if response.text:
                return response.text
            raise RuntimeError("Tomt svar från AI-modellen.")
        except APIError as e:
            last_error = e
            if getattr(e, "code", None) == 503 and attempt < max_attempts:
                time.sleep(attempt * 1.5)
                continue
            raise
    raise last_error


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
                cv_result = generate_cv_with_retry(prompt)
            except APIError as e:
                if getattr(e, "code", None) == 503:
                    error_message = "AI-tjänsten är tillfälligt överbelastad (503) trots nya försök. Vänta några sekunder och försök igen."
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
