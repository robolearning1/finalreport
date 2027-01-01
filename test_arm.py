import time
import pybullet as p
import pybullet_data

p.connect(p.GUI)
p.setAdditionalSearchPath(pybullet_data.getDataPath())
p.setGravity(0, 0, -9.81)

p.loadURDF("plane.urdf")
robot = p.loadURDF("franka_panda/panda.urdf", useFixedBase=True)

for _ in range(240):
    p.stepSimulation()
    time.sleep(1 / 240)

input("アームが見えたら Enter を押して終了...")
p.disconnect()
