import json
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import google.generativeai as genai
import time

# === Step 1: Setup Google Sheets credentials and open sheet ===

SCOPE = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
SERVICE_ACCOUNT_FILE = "educational articles.json"  # Your downloaded service account JSON file

creds = ServiceAccountCredentials.from_json_keyfile_name(SERVICE_ACCOUNT_FILE, SCOPE)
gs_client = gspread.authorize(creds)

SPREADSHEET_URL = "https://docs.google.com/spreadsheets/d/1QtUte0c9PuUfSpPc19oriZmlMIF6vIJ0T_LINLB-Zzk/edit#gid=0"
spreadsheet = gs_client.open_by_url(SPREADSHEET_URL)
sheet = spreadsheet.sheet1  # Using the first worksheet

# === Step 2: Configure Gemini (Google Generative AI) client ===

API_KEY = "AIzaSyAPrPAoCcPyJc2PHuFfUoD_9R2I_KeHcYQ"  # Your Gemini API key
genai.configure(api_key="AIzaSyAPrPAoCcPyJc2PHuFfUoD_9R2I_KeHcYQ")

# === Step 3: List available models and select a text generation capable model ===

print("Fetching available models...")
models = genai.list_models()

# Show all models and find one supporting generateContent
for m in models:
    print(f"Model ID: {m.name} | Description: {m.description}")

MODEL_ID = None
for m in models:
    if "generateContent" in m.supported_generation_methods:
        MODEL_ID = m.name
        break

if MODEL_ID is None:
    raise RuntimeError("No suitable model with 'generateContent' method found.")

print(f"Using model: {MODEL_ID}")

model = genai.GenerativeModel(MODEL_ID)

# === Step 4: Read topics from sheet and generate educational articles ===

rows = sheet.get_all_records()

for i, row in enumerate(rows, start=2):  # start=2 because first row is headers
    topic = row.get('Topic')
    if not topic:
        print(f"Skipping empty topic at row {i}")
        continue

    prompt = f"""
You are an expert educational content writer experienced in creating engaging, age-appropriate, and curriculum-aligned articles for students in grades 1 through 12.

Write a well-structured, informative, and engaging educational article on the following topic:
- Topic: {topic}

Instructions:
- Use clear, simple language suitable for school students.
- Structure the article with a title, introduction, body, and conclusion.
- Provide factual, easy-to-understand explanations with engaging examples.
- Respond ONLY in this JSON format:

{{
  "topic": "{topic}",
  "article": {{
    "introduction": "String - Brief, engaging introduction to the topic",
    "body": "String - Main educational content appropriate for school students",
    "conclusion": "String - Simple summary or takeaway"
  }}
}}
"""

    try:
        response = model.generate_content(
            prompt=prompt,
            temperature=0.7,
            max_output_tokens=1000,
        )
        generated_text = response.candidates[0].output.strip()
        result_json = json.loads(generated_text)

        # Update columns B, C, D for Introduction, Body, Conclusion
        sheet.update_cell(i, 2, result_json['article']['introduction'])
        sheet.update_cell(i, 3, result_json['article']['body'])
        sheet.update_cell(i, 4, result_json['article']['conclusion'])

        print(f"✅ Processed topic '{topic}' at row {i}")

        time.sleep(1)  # To avoid hitting rate limits

    except Exception as e:
        print(f"❌ Error on row {i} with topic '{topic}': {e}")
import json
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import google.generativeai as genai

# === STEP 1: Google Sheets setup ===

scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name('credentials.json', scope)
client = gspread.authorize(creds)

# Your Google Sheets URL and extracting sheet by key
SPREADSHEET_URL = "https://docs.google.com/spreadsheets/d/1QtUte0c9PuUfSpPc19oriZmlMIF6vIJ0T_LINLB-Zzk/edit#gid=0"
sheet_id = SPREADSHEET_URL.split("/d/")[1].split("/")[0]
sheet = client.open_by_key(sheet_id).sheet1  # first sheet

# === STEP 2: Setup Gemini Client ===

genai.configure(api_key="AIzaSyAPrPAoCcPyJc2PHuFfUoD_9R2I_KeHcYQ")  # Your Gemini API key

# === STEP 3: Prepare topics and articles ===

# Predefined topics and articles
topics = ["The Water Cycle", "Photosynthesis", "Solar System", "Volcanoes", "States of Matter"]

def generate_article(topic):
    introduction = f"{topic} is an important topic that helps us understand the world around us."

    if topic == "The Water Cycle":
        body = ("The water cycle shows how water moves around our Earth. Water evaporates from oceans and lakes, "
                "forms clouds in the sky, and then falls as rain or snow. This cycle helps plants grow and fills our rivers.")
        conclusion = "The water cycle is always happening and is important for life on Earth."

    elif topic == "Photosynthesis":
        body = ("Photosynthesis is how plants make their food. They use sunlight, water, and air to create energy. "
                "This process also gives us the oxygen we need to breathe.")
        conclusion = "Photosynthesis keeps plants and animals alive by giving food and clean air."

    elif topic == "Solar System":
        body = ("The solar system is made of the Sun and all the planets that move around it. Earth is one of those planets. "
                "The Sun gives light and heat to all the planets.")
        conclusion = "Our solar system is just one small part of space, but it's our home!"

    elif topic == "Volcanoes":
        body = ("Volcanoes are mountains that can erupt with lava, ash, and gases. Some volcanoes are active, while others sleep for years. "
                "Volcanoes shape the land and can create new islands.")
        conclusion = "Volcanoes are powerful parts of nature that change the Earth's surface."

    elif topic == "States of Matter":
        body = ("Everything around us is made of matter. Matter can be solid, liquid, or gas. Ice is solid, water is liquid, and steam is gas. "
                "These states can change when we heat or cool them.")
        conclusion = "Understanding the states of matter helps us learn how things work in science and everyday life."

    else:
        body = f"{topic} is a fascinating subject. Learning about it helps us grow our knowledge."
        conclusion = f"Studying {topic} helps students become more curious and informed."

    return introduction, body, conclusion

# === STEP 4: Write header and articles to Google Sheet ===

sheet.update('A1', [['Topic', 'Introduction', 'Body', 'Conclusion', 'JSON Output']])

for i, topic in enumerate(topics, start=2):  # Start writing at row 2
    intro, body, conclusion = generate_article(topic)
    json_output = json.dumps({
        "topic": topic,
        "article": {
            "introduction": intro,
            "body": body,
            "conclusion": conclusion
        }
    }, ensure_ascii=False)

    sheet.update(f'A{i}:E{i}', [[topic, intro, body, conclusion, json_output]])

print("✅ Data written to Google Sheets successfully.")
