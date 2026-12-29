import json
import sys
from icalendar import Calendar, Event
from datetime import datetime
from pypdf import PdfReader
from dotenv import load_dotenv
import os
from google import genai
load_dotenv()
key = os.getenv("GEMINI_API_KEY")


if(len(sys.argv) != 3):
    print("Error wrong usage: python %s file.pdf NAME" %(sys.argv[0]))
    sys.exit(1)

if key:
    print("key loaded")
else:
    print("No key found")
    sys.exit(1)

client = genai.Client(http_options={"timeout": 60000})

def extract_text(filename):
    files = PdfReader(filename)
    result = ""
    for page in files.pages:
        result += page.extract_text()
        result += "\n"
    return result


text = extract_text(sys.argv[1])
course = sys.argv[2]

prompt = """Gather all important dates. This includes exam dates and due dates for assignments and homework.
Ignore any repeating items, different items with same due dates are fine.
Use the given year in the outline.
Format it into a JSON list which each item has a "title", "date" and "time", date as YYYY-MM-DD and time using the 24 hour clock. Use each title AS GIVEN. Never guess a date, so if it's not a full date just use "TBA" also include "end_time" same format as time but if it's not given just put "none"
For items that do not have finalized dates or times, just have a placeholder "TBA" instead
Also include "note": if the date or time is not exact, copy the outline's own words about when it happens, like "Week of March 3, afternoon". Otherwise put "none"
return only the JSON nothing else"""

print("Reading the outline...")
try:
    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt + "\n\n" + text,
    )
except Exception as error:
    print("The AI request failed:", error)
    sys.exit(1)

items = json.loads(response.text)

def is_valid_date(date_string):
    try:
        datetime.strptime(date_string, "%Y-%m-%d")
        return True
    except ValueError:
        return False

confirmed = []
needs_date = []

for value in items:
    if(is_valid_date(value["date"])):
        confirmed.append(value)
    else:
        needs_date.append(value)


def get_end(item):
    if(item["end_time"] == "none"):
        return get_start(item)
    else:
        result = item["date"] + " " + item["end_time"]
        result = datetime.strptime(result, "%Y-%m-%d %H:%M")
        return result

def get_start(item):
    result = item["date"] + " " + item["time"]
    result = datetime.strptime(result, "%Y-%m-%d %H:%M")
    return result

cal = Calendar.new()

still_missing = []

for item in needs_date:
    answer = input(f"{item['title']} ({item['note']}) - date YYYY-MM-DD, or Enter to skip: ")
    if is_valid_date(answer):
        item["date"] = answer
        confirmed.append(item)
    else:
        still_missing.append(item)


for number, item in enumerate(confirmed, start=1):
    print(number, item["date"], item["title"], item["time"], item["end_time"])


for item in still_missing:
    print("Still no date:", item["title"])

rem = input("Numbers to remove (Enter for none): ").split()


approved=[]

for number, item in enumerate(confirmed, start=1):
    if(str(number) not in rem):
        approved.append(item)

for item in approved:
    event = Event.new()

    if item["time"] != "TBA" and item["end_time"] not in ("none", "TBA"):
        event.add("summary", course + " " + item["title"])
        event.add("dtstart", get_start(item))
        event.add("dtend", get_end(item))
    else:
        event.add("summary", course + " " + item["title"] + " (due " + item["time"] + ")")
        event.add("dtstart", datetime.strptime(item["date"], "%Y-%m-%d").date())

    cal.add_component(event)

with open("calendar.ics", "wb") as f:
    f.write(cal.to_ical())