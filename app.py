import os
import time
from flask import Flask, render_template, request
from google import genai
from google.genai.errors import APIError

app = Flask(__name__)
client = genai.Client()

MODEL_NAME = "gemini-3.5-flash-lite"


def generate_with_retry(prompt: str, max_attempts: int = 3) -> str:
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
    letter_result = None
    error_message = None

    form_data = {
        "full_name": "",
        "email": "",
        "phone": "",
        "city": "",
        "target_role": "",
        "company_name": "",
        "output_type": "both",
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
        form_data["company_name"] = request.form.get("company_name", "").strip()
        form_data["output_type"] = request.form.get("output_type", "both").strip()
        form_data["industry"] = request.form.get("industry", "Allmän / Blandad").strip()
        form_data["tone"] = request.form.get("tone", "Professionell & Balanserad").strip()
        form_data["highlights"] = request.form.getlist("highlights")
        form_data["user_input"] = request.form.get("user_input", "").strip()

        if form_data["user_input"]:
            contact_parts = [p for p in [form_data["city"], form_data["phone"], form_data["email"]] if p]
            name_line = form_data["full_name"] or "[Ditt Namn]"
            contact_line = " | ".join(contact_parts) if contact_parts else "[Ort] | [Telefonnummer] | [E-postadress]"
            highlights_text = ", ".join(form_data["highlights"]) if form_data["highlights"] else "Inga extra snabbval angivna"
            company_text = form_data["company_name"] or "[Företagets namn]"

            try:
                if form_data["output_type"] in ("cv", "both"):
                    cv_prompt = (
                        "Du är en professionell svensk CV-skribent och karriärcoach. "
                        "Skapa ett välstrukturerat, stilrent och övertygande CV-utkast på svenska.\n\n"
                        "FORMATERINGSREGLER:\n"
                        f"- Börja DIREKT med rubriken `# {name_line}` följt av raden `{contact_line}` (ingen hälsningsfras eller kommentar före/efter).\n"
                        "- Använd avdelningsrubriker (`##`) för: Professionell sammanfattning, Arbetslivserfarenhet, Utbildning samt Färdigheter & Kvalifikationer.\n"
                        "- Använd punktlistor med konkreta meriter.\n"
                        f"- Branschfokus: {form_data['industry']}.\n"
                        f"- Tonläge: {form_data['tone']}.\n"
                        f"- Sökt roll: {form_data['target_role'] or 'Ej specificerad'}.\n"
                        f"- Kvalifikationer att väva in: {highlights_text}.\n\n"
                        f"Kandidatens beskrivning:\n{form_data['user_input']}"
                    )
                    cv_result = generate_with_retry(cv_prompt)

                if form_data["output_type"] in ("letter", "both"):
                    letter_prompt = (
                        "Du är en professionell svensk karriärcoach och skribent. "
                        "Skriv ett personligt, engagerande och välstrukturerat personligt brev på svenska (ca 250–350 ord) i Markdown.\n\n"
                        "FORMATERINGSREGLER:\n"
                        "- Börja DIREKT med en tydlig rubrik `# Personligt brev` följt av hälsningsfras (t.ex. `Hej!` eller `Hej rekryteringsteamet,`) utan inledande meta-text.\n"
                        "- Koppla kandidatens erfarenheter och styrkor konkret till den sökta rollen och varför de passar hos arbetsgivaren.\n"
                        f"- Avsluta med en naturlig avslutningsfras och signaturen `{name_line}`.\n"
                        f"- Sökt roll: {form_data['target_role'] or 'Den utannonserade tjänsten'}.\n"
                        f"- Företag: {company_text}.\n"
                        f"- Branschfokus: {form_data['industry']}.\n"
                        f"- Tonläge: {form_data['tone']}.\n"
                        f"- Kvalifikationer att lyfta: {highlights_text}.\n\n"
                        f"Kandidatens beskrivning:\n{form_data['user_input']}"
                    )
                    letter_result = generate_with_retry(letter_prompt)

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
        letter_result=letter_result,
        form_data=form_data,
        error_message=error_message,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
