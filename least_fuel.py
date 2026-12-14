from angle_optimiser import best_angle, make_simulation
import math
import sys


def fuel_ceiling(drag=True):
    # above this fuel mass the rocket is heavier than its thrust and can't lift off at all
    rocket = make_simulation(45, drag).rocket
    thrust = rocket.fuel.burn_rate * rocket.v_e + rocket.A_e * (rocket.P_e - 101325)
    return thrust / 9.81 - rocket.frame_mass


def least_fuel(target, drag=True, scan_step=10, tolerance=0.01):
    # finds the smallest fuel mass whose best launch angle still reaches `target` metres.
    # returns (fuel, angle, range, number of best_angle searches), or None if unreachable.
    searches = 0
    ceiling = fuel_ceiling(drag) - 0.5

    # step 1: scan upwards in fuel until the max range first reaches the target.
    # that gives a bracket: low fuel falls short, high fuel reaches it.
    low = 0
    high = None
    best = None
    fuel = scan_step
    while fuel <= ceiling:
        angle, rng = best_angle(drag, fuel)
        searches += 1
        print(f"  scan: fuel = {fuel:6.2f} kg -> max range {rng/1000:8.3f} km at {angle:.1f} deg")
        if rng >= target:
            high = fuel
            best = (angle, rng)
            break
        low = fuel
        fuel += scan_step

    if high is None:
        return None

    # step 2: bisection. keep halving the bracket until it's narrower than the tolerance.
    while high - low > tolerance:
        middle = (low + high) / 2
        angle, rng = best_angle(drag, middle)
        searches += 1
        if rng >= target:
            high = middle
            best = (angle, rng)
        else:
            low = middle

    return high, best[0], best[1], searches


if __name__ == "__main__":
    # usage: py least_fuel.py <target distance in km>
    target_km = float(sys.argv[1]) if len(sys.argv) > 1 else 10
    print(f"target: {target_km} km (fuel ceiling {fuel_ceiling():.1f} kg)")
    result = least_fuel(target_km * 1000)
    if result is None:
        print("unreachable: even the most fuel that still lifts off doesn't get there")
    else:
        fuel, angle, rng, searches = result
        print(f"least fuel = {fuel:.2f} kg, launch angle = {angle:.1f} deg, "
              f"range = {rng/1000:.3f} km ({searches} angle searches)")
