
import csv
from time import sleep


y=0
t=0
v=0
g=9.81
dt=0.01
Cd = 1.5
A = 0.05
frame_mass=100
fuel_volume=0.01
fuel_density=820
fuel_mass=fuel_volume*fuel_density
fuel_burn_rate= 0.5
total_mass=fuel_mass+frame_mass

log=[]
while True:
    y_prev=y
    t = t+dt
    if fuel_mass>0:
        fuel_mass = max(0, fuel_mass - fuel_burn_rate * dt)
        thrust=1300
    else:
        thrust=0
    total_mass = frame_mass + fuel_mass
    ρ = 1.225 * 2.718**(-y/8500)
    F_drag = 0.5 * ρ * v**2 * Cd * A * (-1 if v < 0 else 1)
    a = (thrust-F_drag)/total_mass - g
    v = v + a*dt
    y = y + v*dt
    log.append({"t": round(t,2), "y": round(y,2), "v": round(v,2), "fuel": round(fuel_mass,2)})
    if y<=0 and v<=0:
        fraction = y_prev/(y_prev-y)
        t=t-(1-fraction)*dt
        y=0
    log.append({"t": round(t,2), "y": round(y,2), "v": round(v,2), "fuel": round(fuel_mass,2)})
    if y<=0 and v<=0:
        break
with open("flight_log_1.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["t", "y", "v", "fuel"])
    writer.writeheader()
    writer.writerows(row for row in log if row["y"] >= 0)


