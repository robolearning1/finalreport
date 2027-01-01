import json
import os
from google import genai

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("GEMINI_API_KEY が環境変数にセットされていません。")

client = genai.Client(api_key=api_key)

prompt = """
机の上にある赤いブロックを掴んで右側のトレイに置くタスクの、最初の1ステップをJSONだけで返してください。
キーは target_pos (要素3の数値リスト [x, y, z]、xは0.3〜0.6、yは-0.3〜0.3、zは0.05〜0.4) と gripper ("open" または "close") にしてください。
"""

resp = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
    config={"response_mime_type": "application/json"},
)

plan = json.loads(resp.text)
print(json.dumps(plan, indent=2, ensure_ascii=False))
