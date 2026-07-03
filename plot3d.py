import csv
import matplotlib.pyplot as plt

t, x, y, z, v_x, v_y, v_z, v, fuel, altitude, r = [], [], [], [], [], [], [], [], [], [], []

with open("logs/flight_log_17.csv") as f:
    for row in csv.DictReader(f):
        t.append(float(row["t"]))
        x.append(float(row["x"]))
        y.append(float(row["y"]))
        z.append(float(row["z"]))
        v_x.append(float(row["v_x"]))
        v_y.append(float(row["v_y"]))
        v_z.append(float(row["v_z"]))
        v.append(float(row["v"]))
        fuel.append(float(row["fuel"]))
        altitude.append(float(row["altitude"]))
        r.append(float(row["r"]))

fig, axes = plt.subplots(6, 1)
axes[0].plot(t, altitude); axes[0].set_ylabel("Altitude (m)")
axes[1].plot(t, v); axes[1].set_ylabel("V total (m/s)")
axes[2].plot(t, v_x); axes[2].set_ylabel("Vx (m/s)")
axes[3].plot(t, v_y); axes[3].set_ylabel("Vy (m/s)")
axes[4].plot(t, v_z); axes[4].set_ylabel("Vz (m/s)")
axes[5].plot(t, fuel); axes[5].set_ylabel("Fuel (kg)")
axes[5].set_xlabel("Time (s)")

fig2 = plt.figure()
ax3d = fig2.add_subplot(111, projection='3d')
ax3d.plot(x, y, z)
ax3d.set_xlabel("X (m)")
ax3d.set_ylabel("Y (m)")
ax3d.set_zlabel("Z (m)")

plt.show()