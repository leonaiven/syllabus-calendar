# Syllabus to Calendar

Takes a course outline PDF and makes an `.ics` file you can import into Google Calendar. I made it because I was tired of typing every due date in by hand.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pypdf fonttools python-dotenv google-genai icalendar
```

You also need a Gemini API key. Put it in a file called `.env`:

```
GEMINI_API_KEY=your-key-here
```

## Running it

Put your outline in the same folder as the code and run:

```bash
python main.py courseoutline.pdf COURSE
```

It asks you about anything with no exact date, shows you the full list so you can remove what you don't want, then saves `calendar.ics`.

## How it works

The code turns each page of the PDF into plain text and sends it to Gemini, which sends back the dates as JSON. Then it checks that each date is real and builds the calendar file.

You check the list yourself before it saves because the AI gets things wrong sometimes. One time it gave my final an exact date when the outline only said December.

## Testing

I ran it on two of my own outlines and checked the dates by hand. It got all 13 on my math one. My data structures one mostly said things like "week of October 19", so it found the 2 exact dates and asked me about the rest.

## Limitations

- only tested on two outlines
- importing the same file twice gives you duplicates
- doesn't work on scanned PDFs
- crashes if Gemini sends back broken JSON

## What I learned

- using an API for the first time
- reading PDFs and writing files in Python
- how .ics files work
- try/except
- using git properly
