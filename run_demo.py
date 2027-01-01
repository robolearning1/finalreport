import json
import os
import time
import pybullet as p
import pybullet_data
from google import genai

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("GEMINI_API_KEY が環境変数にセットされていません。")

client = genai.Client(api_key=api_key)
resp = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="""
机の上にある赤いブロック（位置 [0.5, 0.0, 0.05]）へ最初に手を伸ばす目標座標をJSONだけで返してください。
形式: {"target_pos": [x, y, z], "gripper": "open"}
""",
    config={"response_mime_type": "application/json"},
)
plan = json.loads(resp.text)
target_pos = plan["target_pos"]
print("Gemini plan:", plan)

p.connect(p.GUI)
p.setAdditionalSearchPath(pybullet_data.getDataPath())
p.setGravity(0, 0, -9.81)

p.loadURDF("plane.urdf")
cube = p.loadURDF("cube_small.urdf", [0.5, 0.0, 0.025])
robot = p.loadURDF("franka_panda/panda.urdf", useFixedBase=True)

end_effector_index = 11
arm_joints = list(range(7))

for _ in range(480):
    joint_positions = p.calculateInverseKinematics(
        robot,
        end_effector_index,
        target_pos,
        maxNumIterations=50,
    )
    for j, pos in zip(arm_joints, joint_positions[:7]):
        p.setJointMotorControl2(robot, j, p.POSITION_CONTROL, targetPosition=pos, force=200)
    p.stepSimulation()
    time.sleep(1 / 240)

input("目標位置へ動いたら Enter を押して終了...")
p.disconnect()
