
import csv
from time import sleep
import math



# to do -
# add a round earth




#constants
t=0
y=0
x=0
v_y=0
v_x=0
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
θ = float(input('enter launch angle(deg. relative to positive x):'))
θ = math.radians(θ)
log=[]

while True:
    y_prev=y
    v_total = math.sqrt(v_x**2 + v_y**2)
    t = t+dt
    # the if block is here to prevent 0 division error thatd be otherwise 
    if fuel_mass>0:
        fuel_mass = max(0, fuel_mass - fuel_burn_rate * dt)
        thrust=1300
    else:
        thrust=0
    # variable mass
    total_mass = frame_mass + fuel_mass
    # atmosphere density
    ρ = 1.225 * 2.718**(-y/8500)
    if v_total > 0:
        #drag is implemented here
        F_drag = 0.5 * ρ * v_total**2 * Cd * A
        F_dragy = -F_drag * (v_y / v_total)
        F_dragx = -F_drag * (v_x / v_total)
    else:
        F_dragy=F_dragx=0
    thrust_y = thrust * math.sin(θ)
    thrust_x = thrust * math.cos(θ)
    a_y = ((thrust_y)+F_dragy)/total_mass - g
    a_x = ((thrust_x)+F_dragx)/total_mass
    v_y = v_y + (a_y)*dt
    v_x = v_x + (a_x)*dt
    y = y + (v_y)*dt
    x = x + (v_x)*dt
    if y<=0 and v_y<=0:
        fraction = y_prev/(y_prev-y)
        t=t-(1-fraction)*dt
        y=0
    log.append({"t": round(t,2), "x": round(x,2), "y": round(y,2), "v_x": round(v_x,2), "v_y": round(v_y,2), "v": round(v_total,2), "fuel": round(fuel_mass,2)})
    if y<=0 and v_y<=0:
        break
with open("flight_log_5.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["t", "x", "y", "v_x", "v_y", "v", "fuel"])
    writer.writeheader()
    writer.writerows(row for row in log if row["y"] >= 0)
