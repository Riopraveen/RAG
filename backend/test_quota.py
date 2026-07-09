import google.generativeai as genai
from config import settings
genai.configure(api_key=settings.GEMINI_API_KEY)
m = genai.GenerativeModel('gemini-2.5-flash')
try:
    m.generate_content('Hello')
except Exception as e:
    print(str(e))
