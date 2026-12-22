from pypdf import PdfReader
from dotenv import load_dotenv
import os
from google import genai
load_dotenv()
key = os.getenv("GEMINI_API_KEY")
client = genai.Client()

if key:
    print("key loaded")
else:
    print("No key found")


def extract_text(filename):
    files = PdfReader(filename)
    result = ""
    for page in files.pages:
        result += page.extract_text()
        result += "\n"
    return result


text = extract_text("mth108.pdf")

prompt = """Gather all important dates. This includes exam dates and due dates for assignments and homework.
Ignore any repeating items, different items with same due dates are fine.
Use the given year in the outline.
Format it this way Title, YYYY-MM-DD, HH:MM using 24 hour clock.
For dates that are not yet finalized write Title, TBA, TBA"""


response = client.interactions.create(model="gemini-3.5-flash", input=prompt + "\n\n" + text)

print(response.output_text)