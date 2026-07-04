import math
import csv
import collections





class Earth():
    def __init__(self):
        self.G = 6.6743*(10**(-11))
        self.M = 5.9722e24
        self.R = 6371000
    
    def gravitation(self,x,y,z,r):
        g_mag = (self.G*self.M/(r**2))
        g_x = -g_mag * (x / r)
        g_y = -g_mag * (y / r)
        g_z = -g_mag * ((z+self.R) / r)
        return g_x, g_y, g_z

class Atmosphere():
    # h_b is base altitude
    # T_b is base temp
    # P_b is base pressure
    # L_b is base lapse rate
    g0 = 9.80665
    R_specific = 287.05
    Layer = collections.namedtuple("Layer", ["h_b", "T_b", "P_b", "L_b"])
    layers = {"T_s":Layer(0,     288.15,  101325,   -0.0065),
              "T_p":Layer(11000, 216.65,  22632.1,   0),
              "S_l":Layer(20000, 216.65,  5474.89,   0.001),
              "S_u":Layer(32000, 228.65,  868.019,   0.0028),
              "S_p":Layer(47000, 270.65,  110.906,   0),
              "M_l":Layer(51000, 270.65,  66.9389,  -0.0028),
              "M_u":Layer(71000, 214.65,  3.95642,  -0.002),
              }
              
    def __init__(self) -> None:
        self.earth = Earth()





    def Atm_temperature(self,altitude):
        if altitude < self.layers["T_p"].h_b:
            layer = self.layers["T_s"]
        elif altitude < self.layers["S_l"].h_b:
            layer = self.layers["T_p"]
        elif altitude < self.layers["S_u"].h_b:
            layer = self.layers["S_l"]
        elif altitude < self.layers["S_p"].h_b:
            layer = self.layers["S_u"]
        elif altitude < self.layers["M_l"].h_b:
            layer = self.layers["S_p"]
        elif altitude < self.layers["M_u"].h_b:
            layer = self.layers["M_l"]
        else:
            layer = self.layers["M_u"]
        T = layer.T_b + layer.L_b*(altitude-layer.h_b)
        return T
        

    def Atm_pressure(self,altitude):
        if altitude < self.layers["T_p"].h_b:
            layer = self.layers["T_s"]
        elif altitude < self.layers["S_l"].h_b:
            layer = self.layers["T_p"]
        elif altitude < self.layers["S_u"].h_b:
            layer = self.layers["S_l"]
        elif altitude < self.layers["S_p"].h_b:
            layer = self.layers["S_u"]
        elif altitude < self.layers["M_l"].h_b:
            layer = self.layers["S_p"]
        elif altitude < self.layers["M_u"].h_b:
            layer = self.layers["M_l"]
        else:
            layer = self.layers["M_u"]

        T = self.Atm_temperature(altitude)
        if layer.L_b == 0:
            P_0 = layer.P_b * math.exp(-self.g0 * (altitude - layer.h_b) / (self.R_specific * layer.T_b))
        else:
            P_0 = layer.P_b * (T / layer.T_b) ** (-self.g0 / (self.R_specific * layer.L_b))
        return P_0
    

        
    def Atm_density(self,altitude):
        if altitude < self.layers["T_p"].h_b:
            layer = self.layers["T_s"]
        elif altitude < self.layers["S_l"].h_b:
            layer = self.layers["T_p"]
        elif altitude < self.layers["S_u"].h_b:
            layer = self.layers["S_l"]
        elif altitude < self.layers["S_p"].h_b:
            layer = self.layers["S_u"]
        elif altitude < self.layers["M_l"].h_b:
            layer = self.layers["S_p"]
        elif altitude < self.layers["M_u"].h_b:
            layer = self.layers["M_l"]
        else:
            layer = self.layers["M_u"]

        T = self.Atm_temperature(altitude)
        P = self.Atm_pressure(altitude)
        ρ = P / (self.R_specific * T)
        return ρ

# class Atmosphere():
#     def __init__(self) -> None:
#         self.earth = Earth()
#     def Atm_density(self,altitude):
#         ρ = 1.225 * 2.718**(-altitude/8500)
#         return ρ
#     def Atm_pressure(self,altitude):
#         P_0 = 101325 * 2.718**(-altitude/8500)
#         return P_0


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
        
        
    def burn(self, fuel_mass, dt):
        return max(0, fuel_mass - self.fuel.burn_rate * dt)

    def get_thrust(self, φ, ψ, P_0):
        thrust = self.fuel.burn_rate * self.v_e + self.A_e*(self.P_e-P_0)
        if self.fuel_mass > 0:
            thrust_x = thrust * math.cos(φ) * math.cos(ψ)
            thrust_y = thrust * math.cos(φ) * math.sin(ψ)
            thrust_z = thrust * math.sin(φ)
            return thrust_x,thrust_y,thrust_z
        else:
            return 0,0,0
    def get_drag(self, v_x, v_y, v_z, v_total, ρ):
        if v_total>0:
            F_drag = 0.5 * ρ * v_total**2 * self.C_d * self.A
            F_dragx = -F_drag * (v_x / v_total)
            F_dragy = -F_drag * (v_y / v_total)
            F_dragz = -F_drag * (v_z / v_total)
            return F_dragx, F_dragy, F_dragz
        else:
            return 0,0,0





class Fuel():
    def __init__(self) -> None:
        self.fuel_density = 820
        self.burn_rate = 0.5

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
        self.dt_min = 1e-4
        self.dt_max = 0.05
        self.tolerance = 1e-9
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
    

    def _derivatives(self,x,y,z,v_x,v_y,v_z,fuel_mass):
        r = math.sqrt(x**2 + y**2 + (z+self.earth.R)**2)
        altitude = r - self.earth.R
        v_total = math.sqrt(v_x**2 + v_y**2 + v_z**2)
        total_mass = self.rocket.frame_mass + fuel_mass
        ρ = self.atmosphere.Atm_density(altitude)
        P_0 = self.atmosphere.Atm_pressure(altitude)
        thrust_x, thrust_y, thrust_z = self.rocket.get_thrust(self.φ, self.ψ, P_0)
        F_dragx, F_dragy, F_dragz = self.rocket.get_drag(v_x, v_y, v_z, v_total, ρ)
        g_x, g_y, g_z = self.earth.gravitation(x, y, z, r)
        a_x = (thrust_x + F_dragx) / total_mass + g_x
        a_y = (thrust_y + F_dragy) / total_mass + g_y
        a_z = (thrust_z + F_dragz) / total_mass + g_z
        return v_x, v_y, v_z, a_x, a_y, a_z


    #region RKF45 coefficients
    # stage time fractions
    c2 = 1/4
    c3 = 3/8
    c4 = 12/13
    c5 = 1
    c6 = 1/2

    # stage combination coefficients
    a21 = 1/4

    a31 = 3/32
    a32 = 9/32

    a41 = 1932/2197
    a42 = -7200/2197
    a43 = 7296/2197

    a51 = 439/216
    a52 = -8
    a53 = 3680/513
    a54 = -845/4104

    a61 = -8/27
    a62 = 2
    a63 = -3544/2565
    a64 = 1859/4104
    a65 = -11/40

    # 4th-order weights
    b1 = 25/216
    b2 = 0
    b3 = 1408/2565
    b4 = 2197/4104
    b5 = -1/5
    b6 = 0

    # 5th-order weights
    b1s = 16/135
    b2s = 0
    b3s = 6656/12825
    b4s = 28561/56430
    b5s = -9/50
    b6s = 2/55
    #endregion

    def run(self):
        while True:
            altitude_prev = self.altitude
            x_prev, y_prev, z_prev = self.x, self.y, self.z
            v_x_prev, v_y_prev, v_z_prev = self.v_x, self.v_y, self.v_z
            fuel_prev = self.rocket.fuel_mass
            k1 = self._derivatives(self.x,self.y,self.z,self.v_x,self.v_y,self.v_z,self.rocket.fuel_mass)
            v_x_k1, v_y_k1, v_z_k1, a_x_k1, a_y_k1, a_z_k1 = k1
            x_k2 = self.x + v_x_k1*self.dt*self.a21
            y_k2 = self.y + v_y_k1*self.dt*self.a21
            z_k2 = self.z + v_z_k1*self.dt*self.a21
            v_x_k2 = self.v_x + a_x_k1*self.dt*self.a21
            v_y_k2 = self.v_y + a_y_k1*self.dt*self.a21
            v_z_k2 = self.v_z + a_z_k1*self.dt*self.a21
            fuel_k2 = self.rocket.burn(self.rocket.fuel_mass, self.c2 * self.dt)

            k2 = self._derivatives(x_k2,y_k2,z_k2,v_x_k2,v_y_k2,v_z_k2,fuel_k2)
            _,_,_, a_x_k2 , a_y_k2, a_z_k2 = k2
            x_k3 = self.x + v_x_k1*self.dt*self.a31 + v_x_k2*self.dt*self.a32
            y_k3 = self.y + v_y_k1*self.dt*self.a31 + v_y_k2*self.dt*self.a32
            z_k3 = self.z + v_z_k1*self.dt*self.a31 + v_z_k2*self.dt*self.a32
            v_x_k3 = self.v_x + a_x_k1*self.dt*self.a31 + a_x_k2*self.dt*self.a32
            v_y_k3 = self.v_y + a_y_k1*self.dt*self.a31 + a_y_k2*self.dt*self.a32
            v_z_k3 = self.v_z + a_z_k1*self.dt*self.a31 + a_z_k2*self.dt*self.a32
            fuel_k3 = self.rocket.burn(self.rocket.fuel_mass, self.c3 * self.dt)

            k3 = self._derivatives(x_k3, y_k3, z_k3, v_x_k3, v_y_k3, v_z_k3, fuel_k3)
            _,_,_, a_x_k3, a_y_k3, a_z_k3 = k3
            x_k4 = self.x + v_x_k1*self.dt*self.a41 + v_x_k2*self.dt*self.a42 + v_x_k3*self.dt*self.a43
            y_k4 = self.y + v_y_k1*self.dt*self.a41 + v_y_k2*self.dt*self.a42 + v_y_k3*self.dt*self.a43
            z_k4 = self.z + v_z_k1*self.dt*self.a41 + v_z_k2*self.dt*self.a42 + v_z_k3*self.dt*self.a43
            v_x_k4 = self.v_x + a_x_k1*self.dt*self.a41 + a_x_k2*self.dt*self.a42 + a_x_k3*self.dt*self.a43
            v_y_k4 = self.v_y + a_y_k1*self.dt*self.a41 + a_y_k2*self.dt*self.a42 + a_y_k3*self.dt*self.a43
            v_z_k4 = self.v_z + a_z_k1*self.dt*self.a41 + a_z_k2*self.dt*self.a42 + a_z_k3*self.dt*self.a43
            fuel_k4 = self.rocket.burn(self.rocket.fuel_mass, self.c4 * self.dt)

            k4 = self._derivatives(x_k4, y_k4, z_k4, v_x_k4, v_y_k4, v_z_k4, fuel_k4)
            _,_,_, a_x_k4, a_y_k4, a_z_k4 = k4
            x_k5 = self.x + v_x_k1*self.dt*self.a51 + v_x_k2*self.dt*self.a52 + v_x_k3*self.dt*self.a53 + v_x_k4*self.dt*self.a54
            y_k5 = self.y + v_y_k1*self.dt*self.a51 + v_y_k2*self.dt*self.a52 + v_y_k3*self.dt*self.a53 + v_y_k4*self.dt*self.a54
            z_k5 = self.z + v_z_k1*self.dt*self.a51 + v_z_k2*self.dt*self.a52 + v_z_k3*self.dt*self.a53 + v_z_k4*self.dt*self.a54
            v_x_k5 = self.v_x + a_x_k1*self.dt*self.a51 + a_x_k2*self.dt*self.a52 + a_x_k3*self.dt*self.a53 + a_x_k4*self.dt*self.a54
            v_y_k5 = self.v_y + a_y_k1*self.dt*self.a51 + a_y_k2*self.dt*self.a52 + a_y_k3*self.dt*self.a53 + a_y_k4*self.dt*self.a54
            v_z_k5 = self.v_z + a_z_k1*self.dt*self.a51 + a_z_k2*self.dt*self.a52 + a_z_k3*self.dt*self.a53 + a_z_k4*self.dt*self.a54
            fuel_k5 = self.rocket.burn(self.rocket.fuel_mass, self.c5 * self.dt)

            k5 = self._derivatives(x_k5, y_k5, z_k5, v_x_k5, v_y_k5, v_z_k5, fuel_k5)
            _,_,_, a_x_k5, a_y_k5, a_z_k5 = k5
            x_k6 = self.x + v_x_k1*self.dt*self.a61 + v_x_k2*self.dt*self.a62 + v_x_k3*self.dt*self.a63 + v_x_k4*self.dt*self.a64 + v_x_k5*self.dt*self.a65
            y_k6 = self.y + v_y_k1*self.dt*self.a61 + v_y_k2*self.dt*self.a62 + v_y_k3*self.dt*self.a63 + v_y_k4*self.dt*self.a64 + v_y_k5*self.dt*self.a65
            z_k6 = self.z + v_z_k1*self.dt*self.a61 + v_z_k2*self.dt*self.a62 + v_z_k3*self.dt*self.a63 + v_z_k4*self.dt*self.a64 + v_z_k5*self.dt*self.a65
            v_x_k6 = self.v_x + a_x_k1*self.dt*self.a61 + a_x_k2*self.dt*self.a62 + a_x_k3*self.dt*self.a63 + a_x_k4*self.dt*self.a64 + a_x_k5*self.dt*self.a65
            v_y_k6 = self.v_y + a_y_k1*self.dt*self.a61 + a_y_k2*self.dt*self.a62 + a_y_k3*self.dt*self.a63 + a_y_k4*self.dt*self.a64 + a_y_k5*self.dt*self.a65
            v_z_k6 = self.v_z + a_z_k1*self.dt*self.a61 + a_z_k2*self.dt*self.a62 + a_z_k3*self.dt*self.a63 + a_z_k4*self.dt*self.a64 + a_z_k5*self.dt*self.a65
            fuel_k6 = self.rocket.burn(self.rocket.fuel_mass, self.c6 * self.dt)

            k6 = self._derivatives(x_k6, y_k6, z_k6, v_x_k6, v_y_k6, v_z_k6, fuel_k6)
            _,_,_, a_x_k6, a_y_k6, a_z_k6 = k6
           
            x_k4th = self.x + self.dt*(self.b1*v_x_k1 + self.b2*v_x_k2 + self.b3*v_x_k3 + self.b4*v_x_k4 + self.b5*v_x_k5+self.b6*v_x_k6)
            y_k4th = self.y + self.dt*(self.b1*v_y_k1 + self.b2*v_y_k2 + self.b3*v_y_k3 + self.b4*v_y_k4 + self.b5*v_y_k5+self.b6*v_y_k6)
            z_k4th = self.z + self.dt*(self.b1*v_z_k1 + self.b2*v_z_k2 + self.b3*v_z_k3 + self.b4*v_z_k4 + self.b5*v_z_k5+self.b6*v_z_k6)
            v_x_k4th = self.v_x + self.dt*(self.b1*a_x_k1 + self.b2*a_x_k2 + self.b3*a_x_k3 + self.b4*a_x_k4 + self.b5*a_x_k5 + self.b6*a_x_k6)
            v_y_k4th = self.v_y + self.dt*(self.b1*a_y_k1 + self.b2*a_y_k2 + self.b3*a_y_k3 + self.b4*a_y_k4 + self.b5*a_y_k5 + self.b6*a_y_k6)
            v_z_k4th = self.v_z + self.dt*(self.b1*a_z_k1 + self.b2*a_z_k2 + self.b3*a_z_k3 + self.b4*a_z_k4 + self.b5*a_z_k5 + self.b6*a_z_k6)

            x_k5th = self.x + self.dt*(self.b1s*v_x_k1 + self.b2s*v_x_k2 + self.b3s*v_x_k3 + self.b4s*v_x_k4 + self.b5s*v_x_k5+self.b6s*v_x_k6)
            y_k5th = self.y + self.dt*(self.b1s*v_y_k1 + self.b2s*v_y_k2 + self.b3s*v_y_k3 + self.b4s*v_y_k4 + self.b5s*v_y_k5+self.b6s*v_y_k6)
            z_k5th = self.z + self.dt*(self.b1s*v_z_k1 + self.b2s*v_z_k2 + self.b3s*v_z_k3 + self.b4s*v_z_k4 + self.b5s*v_z_k5+self.b6s*v_z_k6)
            v_x_k5th = self.v_x + self.dt*(self.b1s*a_x_k1 + self.b2s*a_x_k2 + self.b3s*a_x_k3 + self.b4s*a_x_k4 + self.b5s*a_x_k5 + self.b6s*a_x_k6)
            v_y_k5th = self.v_y + self.dt*(self.b1s*a_y_k1 + self.b2s*a_y_k2 + self.b3s*a_y_k3 + self.b4s*a_y_k4 + self.b5s*a_y_k5 + self.b6s*a_y_k6)
            v_z_k5th = self.v_z + self.dt*(self.b1s*a_z_k1 + self.b2s*a_z_k2 + self.b3s*a_z_k3 + self.b4s*a_z_k4 + self.b5s*a_z_k5 + self.b6s*a_z_k6)

            error_x = abs(x_k4th - x_k5th)
            error_y = abs(y_k4th - y_k5th)
            error_z = abs(z_k4th - z_k5th)
            error_v_x = abs(v_x_k4th - v_x_k5th)
            error_v_y = abs(v_y_k4th - v_y_k5th)
            error_v_z = abs(v_z_k4th - v_z_k5th)

            maxae = max(error_x, error_y, error_z, error_v_x, error_v_y, error_v_z)
            safe_error = max(maxae, 1e-12)
            new_dt = self.dt * 0.9 * (self.tolerance / safe_error)**0.2
            new_dt = max(self.dt_min, min(new_dt, self.dt_max))

            if maxae <= self.tolerance:
                self.t += self.dt
                self.x = x_k5th
                self.y = y_k5th
                self.z = z_k5th
                self.v_x = v_x_k5th
                self.v_y = v_y_k5th
                self.v_z = v_z_k5th
                self.rocket.fuel_mass = self.rocket.burn(self.rocket.fuel_mass, self.dt)
                self.r = math.sqrt(self.x**2 + self.y**2 + (self.z+self.earth.R)**2)
                self.altitude = self.r - self.earth.R
                v_total = math.sqrt(self.v_x**2 + self.v_y**2 + self.v_z**2)
                v_r = (self.v_x * self.x + self.v_y * self.y + self.v_z * (self.z + self.earth.R)) / self.r
                if self.r <= self.earth.R and v_r <= 0:
                    self._landing_interpolation(altitude_prev, x_prev, y_prev, z_prev, v_x_prev, v_y_prev, v_z_prev, fuel_prev)
                    v_total = math.sqrt(self.v_x**2 + self.v_y**2 + self.v_z**2)
                    self.flightlogger.record(self.t, self.x, self.y, self.z, self.v_x, self.v_y, self.v_z, v_total, self.rocket.fuel_mass, self.altitude, self.r)
                    break
                self.flightlogger.record(self.t, self.x, self.y, self.z, self.v_x, self.v_y, self.v_z, v_total, self.rocket.fuel_mass, self.altitude, self.r)
                self.dt = new_dt
            else:
                self.dt = new_dt

    def _landing_interpolation(self, altitude_prev, x_prev, y_prev, z_prev, v_x_prev, v_y_prev, v_z_prev, fuel_prev):
        fraction = altitude_prev / (altitude_prev - self.altitude)
        self.t = self.t - (1 - fraction) * self.dt
        self.x = x_prev + fraction * (self.x - x_prev)
        self.y = y_prev + fraction * (self.y - y_prev)
        self.z = z_prev + fraction * (self.z - z_prev)
        self.v_x = v_x_prev + fraction * (self.v_x - v_x_prev)
        self.v_y = v_y_prev + fraction * (self.v_y - v_y_prev)
        self.v_z = v_z_prev + fraction * (self.v_z - v_z_prev)
        self.rocket.fuel_mass = fuel_prev + fraction * (self.rocket.fuel_mass - fuel_prev)
        self.r = math.sqrt(self.x**2 + self.y**2 + (self.z+self.earth.R)**2)
        self.altitude = self.r - self.earth.R
    def write_results(self, filename):
        self.flightlogger.write_csv(filename)

φ = math.radians(float(input('enter elevation (deg): ')))
ψ = math.radians(float(input('enter azimuth (deg): ')))
sim = Simulation(φ, ψ)
sim.run()
sim.write_results("logs/flight_log_18.csv")