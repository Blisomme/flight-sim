from TrajectorySim import Simulation, Atmosphere
import math

def report(name, expected, got, threshold):
    rel_err = abs(got - expected) / abs(expected)
    if rel_err > threshold:
        print(f"name = {name}, error = {rel_err}, expected = {expected},  got = {got} state = FAIL")
        return False
    else:
        print(f"name = {name}, error = {rel_err}, expected = {expected}, got = {got}, state = PASS")
        return True 

def test_rocket_equation():
    simulation = Simulation(φ = math.radians(90), ψ = math.radians(0))
    simulation.earth.gravitation = lambda x, y, z, r: (0, 0, 0)
    simulation.rocket.C_d, simulation.rocket.A_e = 0, 0
    full_mass = simulation.rocket.fuel_mass + simulation.rocket.frame_mass
    empty_mass = simulation.rocket.frame_mass
    simulation.run(t_end = 20)
    expected = simulation.rocket.v_e * math.log(full_mass/empty_mass)
    got = math.sqrt(simulation.v_x**2 + simulation.v_y**2 + simulation.v_z**2)
    return report("rocket eq. test", expected, got, 1e-6)
    

 
def energy_conservation_test():
    simulation = Simulation(φ = math.radians(60), ψ = math.radians(0))
    simulation.rocket.fuel_mass = 0
    simulation.rocket.C_d = 0
    simulation.v_x = math.cos(math.radians(60))*1500
    simulation.v_z = math.sin(math.radians(60))*1500
    simulation.v_y = 0
    expected = 0.5 *(simulation.v_x**2 + simulation.v_z**2) - simulation.earth.G*simulation.earth.M/simulation.earth.R
    simulation.run()
    biggest_dif = 0
    worst_E = expected
    for row in simulation.flightlogger.log[:-1]:
        E = 0.5 * (row["v_x"]**2 + row["v_z"]**2 + row["v_y"]**2) - simulation.earth.G*simulation.earth.M/row["r"]
        dif = abs(E - expected)
        if dif > biggest_dif:
            biggest_dif = dif
            worst_E = E
    got = worst_E
    return report("energy test", expected, got, 1e-8)


def terminal_velocity_test():
    simulation = Simulation(φ = math.radians(90), ψ = math.radians(0))
    simulation.rocket.fuel_mass = 0
    simulation.earth.gravitation = lambda x,y,z,r: (0,0,-9.81)
    simulation.atmosphere.Atm_density = lambda alt : (1.225)
    simulation.z = 5000
    simulation.altitude = 5000
    simulation.run(t_end = 30)
    v_t = math.sqrt((2 * simulation.rocket.frame_mass * 9.81)/(1.225 * simulation.rocket.C_d * simulation.rocket.A))
    expected = v_t * math.tanh(9.81 * simulation.t / v_t)
    got = -simulation.v_z
    return report ("terminal velocity test", expected, got, 1e-6)



def fixed_step_run(h, t_end):
    simulation = Simulation(φ = math.radians(60), ψ = math.radians(0))
    simulation.rocket.C_d = 0
    simulation.rocket.fuel_mass = 0
    simulation.v_x = math.cos(math.radians(60))*1500
    simulation.v_z = math.sin(math.radians(60))*1500
    simulation.dt, simulation.dt_max, simulation.dt_min = h ,h , h
    simulation.tolerance = float("inf")
    simulation.run(t_end)
    if simulation.t < t_end - 1e-6:
        print("error : t_end too short")
    return simulation.x , simulation.y , simulation.z

def convergence_test():
    t_end = 240
    rx, ry, rz = fixed_step_run(t_end/480,t_end)
    divisors = [4, 6, 8, 12, 16, 24]
    hs = []
    errors = []

    for divisor in divisors:
        h = t_end / divisor
        x, y, z = fixed_step_run(h, t_end)
        error = math.sqrt((x - rx)**2 + (y - ry)**2 + (z - rz)**2)
        hs.append(h)
        errors.append(error)

    passed = True
    for i in range(len(hs) - 1):
        p = math.log(errors[i] / errors[i+1]) / math.log(hs[i] / hs[i+1])
        if not report(f"order, h = {hs[i]} -> {hs[i+1]}", 5, p, 0.06):
            passed = False
    return passed


if __name__ == "__main__":
    test_rocket_equation()
    energy_conservation_test()
    terminal_velocity_test()
    convergence_test()



