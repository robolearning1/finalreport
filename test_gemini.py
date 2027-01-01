import os
from google import genai

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("GEMINI_API_KEY が環境変数にセットされていません。")

client = genai.Client(api_key=api_key)
resp = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="ロボットアームに『赤cubeを掴んで右に置く』指示を出すとき、最初の1手を1文で答えて。",
)
print(resp.text)
