from google import genai

client = genai.Client()

info = input("Skriv kort om dig, din erfarenhet och rollen du söker: ")

prompt = (
    "Skapa ett kort och tydligt CV-utkast (sammanfattning och punktlistor) "
    f"baserat på detta underlag: {info}"
)

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
)

print("\nFörslag på CV-text:")
print(response.text)
