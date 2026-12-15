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
    error_message = None

    form_data = {
        "full_name": "",
        "email": "",
        "phone": "",
        "city": "",
        "target_role": "",
        "industry": "Allmän / Blandad",
        "tone": "Professionell & Balanserad",
        "highlights": [],
        "user_input": "",
    }

    if request.method == "POST":
        form_data["full_name"] = request.form.get("full_name", "").strip()
        form_data["email"] = request.form.get("email", "").strip()
        form_data["phone"] = request.form.get("phone", "").strip()
        form_data["city"] = request.form.get("city", "").strip()
        form_data["target_role"] = request.form.get("target_role", "").strip()
        form_data["industry"] = request.form.get("industry", "Allmän / Blandad").strip()
        form_data["tone"] = request.form.get("tone", "Professionell & Balanserad").strip()
        form_data["highlights"] = request.form.getlist("highlights")
        form_data["user_input"] = request.form.get("user_input", "").strip()

        if form_data["user_input"]:
            contact_parts = []
            if form_data["city"]:
                contact_parts.append(form_data["city"])
            if form_data["phone"]:
                contact_parts.append(form_data["phone"])
            if form_data["email"]:
                contact_parts.append(form_data["email"])

            name_line = form_data["full_name"] if form_data["full_name"] else "[Ditt Namn]"
            contact_line = " | ".join(contact_parts) if contact_parts else "[Ort] | [Telefonnummer] | [E-postadress]"
            highlights_text = ", ".join(form_data["highlights"]) if form_data["highlights"] else "Inga extra snabbval angivna"

            prompt = (
                "Du är en professionell svensk CV-skribent och karriärcoach. "
                "Skapa ett välstrukturerat, stilrent och övertygande CV-utkast på svenska utifrån uppgifterna nedan.\n\n"
                "FORMATERINGSREGLER:\n"
                f"- Börja DIREKT med rubriken `# {name_line}` följt av raden `{contact_line}` (ingen hälsningsfras, ingen inledande kommentar och ingen avslutande förklaring).\n"
                "- Använd tydliga avdelningsrubriker (`##`) för: Professionell sammanfattning, Arbetslivserfarenhet, Utbildning samt Färdigheter & Kvalifikationer.\n"
                "- Använd punktlistor med konkreta meriter och resultat.\n"
                f"- Anpassa ordval och fokus mot branschen: {form_data['industry']}.\n"
                f"- Skriv i tonläget: {form_data['tone']}.\n"
                f"- Sökt roll/mål: {form_data['target_role'] or 'Ej specificerad – lyft fram kandidatens bredd och styrkor'}.\n"
                f"- Viktiga kvalifikationer att väva in: {highlights_text}.\n\n"
                f"Kandidatens beskrivning av erfarenhet och utbildning:\n{form_data['user_input']}"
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
        form_data=form_data,
        error_message=error_message,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
