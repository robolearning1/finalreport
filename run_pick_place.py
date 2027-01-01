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
机の上の赤いブロック [0.5, 0.0, 0.025] を掴んで、右側のトレイ [0.45, -0.25, 0.05] に置く計画を
JSONだけで返してください。
形式:
{
  "steps": [
    {"name": "above_pick", "pos": [0.5, 0.0, 0.22], "gripper": "open"},
    {"name": "pick", "pos": [0.5, 0.0, 0.08], "gripper": "close"},
    {"name": "lift", "pos": [0.5, 0.0, 0.28], "gripper": "close"},
    {"name": "above_place", "pos": [0.45, -0.25, 0.25], "gripper": "close"},
    {"name": "place", "pos": [0.45, -0.25, 0.12], "gripper": "open"}
  ]
}
""",
    config={"response_mime_type": "application/json"},
)
plan = json.loads(resp.text)
print("Plan:", json.dumps(plan, indent=2, ensure_ascii=False))

p.connect(p.GUI)
p.setAdditionalSearchPath(pybullet_data.getDataPath())
p.setGravity(0, 0, -9.81)

p.loadURDF("plane.urdf")
cube = p.loadURDF("cube_small.urdf", [0.5, 0.0, 0.025])
robot = p.loadURDF("franka_panda/panda.urdf", useFixedBase=True)

end_effector_index = 11
arm_joints = list(range(7))
finger_joints = [9, 10]

def move_to(target_pos, gripper_state, steps=240):
    target_finger = 0.04 if gripper_state == "open" else 0.0
    for _ in range(steps):
        joint_positions = p.calculateInverseKinematics(
            robot,
            end_effector_index,
            target_pos,
            maxNumIterations=50,
        )
        for j, pos in zip(arm_joints, joint_positions[:7]):
            p.setJointMotorControl2(robot, j, p.POSITION_CONTROL, targetPosition=pos, force=200)
        for f in finger_joints:
            p.setJointMotorControl2(robot, f, p.POSITION_CONTROL, targetPosition=target_finger, force=100)
        p.stepSimulation()
        time.sleep(1 / 240)

for step in plan.get("steps", []):
    print(f"Executing: {step.get('name')} -> {step.get('pos')} ({step.get('gripper')})")
    move_to(step["pos"], step.get("gripper", "open"))

input("一連の動きが終わったら Enter を押して終了...")
p.disconnect()
