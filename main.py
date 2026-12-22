import json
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
Format it into a JSON list which each item has a "title", "date" and "time", date as YYYY-MM-DD and time using the 24 hour clock. Use each title AS GIVEN. Never guess a date, so if it's not a full date just use "TBA"
For items that do not have finalized dates or times, just have a placeholder "TBA" instead
return only the JSON nothing else """


response = client.interactions.create(model="gemini-3.1-flash-lite", input=prompt + "\n\n" + text)

items = json.loads(response.output_text)

for value in items:
    print(value["title"], value["date"])
