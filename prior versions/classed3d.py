import math
import csv
 
 
class Earth():
    def __init__(self):
        self.G = 6.6743*(10**(-11))
        self.M = 5.9722e24
        self.R = 6371000
    
    def gravitation(self, x, y, z, r):
        g_mag = (self.G * self.M / (r**2))
        g_x = -g_mag * (x / r)
        g_y = -g_mag * (y / r)
        g_z = -g_mag * ((z + self.R) / r)
        return g_x, g_y, g_z
 
 
class Atmosphere():
    def __init__(self) -> None:
        self.earth = Earth()
 
    def Atm_density(self, altitude):
        ρ = 1.225 * 2.718**(-altitude / 8500)
        return ρ
 
    def Atm_pressure(self, altitude):
        P_0 = 101325 * 2.718**(-altitude / 8500)
        return P_0
 
 
class Fuel():
    def __init__(self) -> None:
        self.fuel_density = 820
        self.burn_rate = 0.5
 
 
class Rocket():
    def __init__(self):
        self.fuel = Fuel()
        self.frame_mass = 100
        self.fuel_volume = 0.008
        self.C_d = 1.5
        self.A = 0.1
        self.v_e = 3000
        self.A_e = 0.01
        self.P_e = 150000
        self.fuel_mass = self.fuel.fuel_density * self.fuel_volume
        self.total_mass = self.fuel_mass + self.frame_mass
 
    def burn(self, dt):
        self.fuel_mass = max(0, self.fuel_mass - self.fuel.burn_rate * dt)
        self.total_mass = self.frame_mass + self.fuel_mass
 
    def get_thrust(self, φ, ψ, P_0):
        thrust = self.fuel.burn_rate * self.v_e + self.A_e * (self.P_e - P_0)
        if self.fuel_mass > 0:
            thrust_x = thrust * math.cos(φ) * math.cos(ψ)
            thrust_y = thrust * math.cos(φ) * math.sin(ψ)
            thrust_z = thrust * math.sin(φ)
            return thrust_x, thrust_y, thrust_z
        else:
            return 0, 0, 0
 
    def get_drag(self, v_x, v_y, v_z, v_total, ρ):
        if v_total > 0:
            F_drag = 0.5 * ρ * v_total**2 * self.C_d * self.A
            F_dragx = -F_drag * (v_x / v_total)
            F_dragy = -F_drag * (v_y / v_total)
            F_dragz = -F_drag * (v_z / v_total)
            return F_dragx, F_dragy, F_dragz
        else:
            return 0, 0, 0
 
 
class FlightLogger:
    def __init__(self):
        self.log = []
 
    def record(self, t, x, y, z, v_x, v_y, v_z, v_total, fuel_mass, altitude, r):
        self.log.append({
            "t": round(t, 2),
            "x": round(x, 2),
            "y": round(y, 2),
            "z": round(z, 2),
            "v_x": round(v_x, 2),
            "v_y": round(v_y, 2),
            "v_z": round(v_z, 2),
            "v": round(v_total, 2),
            "fuel": round(fuel_mass, 2),
            "altitude": round(altitude, 2),
            "r": round(r, 2)
        })
 
    def write_csv(self, filename):
        with open(filename, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["t", "x", "y", "z", "v_x", "v_y", "v_z", "v", "fuel", "altitude", "r"])
            writer.writeheader()
            writer.writerows(row for row in self.log if row["altitude"] >= 0)
 
 
class Simulation():
    def __init__(self, φ, ψ):
        self.dt = 0.01
        self.t = 0
        self.x = 0
        self.y = 0
        self.z = 0
        self.v_x = 0
        self.v_y = 0
        self.v_z = 0
        self.earth = Earth()
        self.atmosphere = Atmosphere()
        self.rocket = Rocket()
        self.flightlogger = FlightLogger()
        self.r = self.earth.R
        self.altitude = self.r - self.earth.R
        self.φ = φ
        self.ψ = ψ
 
    def run(self):
        while True:
            altitude_prev = self.altitude
            self.t += self.dt
            v_total = math.sqrt(self.v_x**2 + self.v_y**2 + self.v_z**2)
            self.rocket.burn(self.dt)
            total_mass = self.rocket.total_mass
            ρ = self.atmosphere.Atm_density(self.altitude)
            P_0 = self.atmosphere.Atm_pressure(self.altitude)
            thrust_x, thrust_y, thrust_z = self.rocket.get_thrust(self.φ, self.ψ, P_0)
            F_dragx, F_dragy, F_dragz = self.rocket.get_drag(self.v_x, self.v_y, self.v_z, v_total, ρ)
            g_x, g_y, g_z = self.earth.gravitation(self.x, self.y, self.z, self.r)
            a_x = (thrust_x + F_dragx) / total_mass + g_x
            a_y = (thrust_y + F_dragy) / total_mass + g_y
            a_z = (thrust_z + F_dragz) / total_mass + g_z
            self.v_x += a_x * self.dt
            self.v_y += a_y * self.dt
            self.v_z += a_z * self.dt
            self.x += self.v_x * self.dt
            self.y += self.v_y * self.dt
            self.z += self.v_z * self.dt
            self.r = math.sqrt(self.x**2 + self.y**2 + (self.z + self.earth.R)**2)
            self.altitude = self.r - self.earth.R
            v_r = (self.v_x * self.x + self.v_y * self.y + self.v_z * (self.z + self.earth.R)) / self.r
            self.flightlogger.record(self.t, self.x, self.y, self.z, self.v_x, self.v_y, self.v_z, v_total, self.rocket.fuel_mass, self.altitude, self.r)
            if self.r <= self.earth.R and v_r <= 0:
                self._landing_interpolation(altitude_prev)
                break
 
    def _landing_interpolation(self, altitude_prev):
        fraction = altitude_prev / (altitude_prev - self.altitude)
        self.t = self.t - (1 - fraction) * self.dt
 
    def write_results(self, filename):
        self.flightlogger.write_csv(filename)
 
 
φ = math.radians(float(input('enter elevation (deg): ')))
ψ = math.radians(float(input('enter azimuth (deg): ')))
sim = Simulation(φ, ψ)
sim.run()
sim.write_results("flight_log_15.csv")