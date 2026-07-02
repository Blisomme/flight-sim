import csv
import matplotlib.pyplot as plt

t, x, y, v_x, v_y, v, altitude, r = [], [], [], [], [], [], [], []

with open("flight_log_5.csv") as f:
    for row in csv.DictReader(f):
        t.append(float(row["t"]))
        x.append(float(row["x"]))
        y.append(float(row["y"]))
        v_x.append(float(row["v_x"]))
        v_y.append(float(row["v_y"]))
        v.append(float(row["v"]))
        altitude.append(float(row["altitude"]))
        r.append(float(row["r"]))

fig, (ax1, ax2, ax3, ax4, ax5) = plt.subplots(5, 1)
ax1.plot(t, altitude)
ax1.set_ylabel("Altitude (m)")
ax2.plot(t, x)
ax2.set_ylabel("X (m)")
ax3.plot(t, v)
ax3.set_ylabel("V total (m/s)")
ax4.plot(t, v_x)
ax4.set_ylabel("Vx (m/s)")
ax5.plot(t, v_y)
ax5.set_ylabel("Vy (m/s)")
ax5.set_xlabel("Time (s)")

fig2, ax_traj = plt.subplots()
ax_traj.plot(x, y)
ax_traj.set_xlabel("X (m)")
ax_traj.set_ylabel("Y (m)")
ax_traj.set_aspect("equal")

plt.show()