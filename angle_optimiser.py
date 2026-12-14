from TrajectorySim import Simulation
import math


def ground_range(simulation):
    # distance along Earth's surface from the launch point (origin) to the rocket.
    # Earth's centre is at (0, 0, -R), so the angle at the centre between
    # launch and landing is atan2(horizontal distance, z + R).
    R = simulation.earth.R
    horizontal = math.sqrt(simulation.x**2 + simulation.y**2)
    return R * math.atan2(horizontal, simulation.z + R)


def min_liftoff_angle(simulation):
    # below this angle the vertical part of the thrust can't hold up the weight,
    # so the rocket never leaves the ground
    rocket = simulation.rocket
    thrust = rocket.fuel.burn_rate * rocket.v_e + rocket.A_e * (rocket.P_e - 101325)
    weight = (rocket.frame_mass + rocket.fuel_mass) * 9.81
    if weight >= thrust:
        return None   # too heavy to lift off at any angle
    return math.degrees(math.asin(weight / thrust))


def make_simulation(angle_deg, drag=True, fuel=None):
    simulation = Simulation(φ = math.radians(angle_deg), ψ = math.radians(0))
    if not drag:
        simulation.rocket.C_d = 0
    if fuel is not None:
        simulation.rocket.fuel_mass = fuel
    return simulation


def range_for(angle_deg, drag=True, fuel=None):
    simulation = make_simulation(angle_deg, drag, fuel)
    simulation.run(t_end = 100000)   # stops at landing; t_end is only a safety net
    return ground_range(simulation)


def sweep(start, stop, step, drag=True, fuel=None):
    # run every angle from start to stop and return (angle, range) pairs
    results = []
    angle = start
    while angle <= stop + 1e-9:
        results.append((angle, range_for(angle, drag, fuel)))
        angle += step
    return results


def best_of(results):
    best_angle, best_range = results[0]
    for angle, rng in results:
        if rng > best_range:
            best_angle, best_range = angle, rng
    return best_angle, best_range


def best_angle(drag=True, fuel=None):
    # returns (best angle, max range), or (None, 0) if the rocket can't lift off
    lowest = min_liftoff_angle(make_simulation(45, drag, fuel))
    if lowest is None:
        return None, 0
    lowest = lowest + 0.5

    # coarse pass: every 2 degrees
    coarse_angle, _ = best_of(sweep(lowest, 89, 2, drag, fuel))

    # fine pass: every 0.1 degree around the coarse best, never below lift-off
    start = max(lowest, coarse_angle - 2)
    stop = min(89, coarse_angle + 2)
    return best_of(sweep(start, stop, 0.1, drag, fuel))


def plot_range_vs_angle(filename):
    import matplotlib.pyplot as plt
    import os

    lowest = min_liftoff_angle(make_simulation(45)) + 0.5
    with_drag = sweep(lowest, 89, 0.5, drag=True)
    without_drag = sweep(lowest, 89, 0.5, drag=False)
    best_drag = best_angle(drag=True)
    best_vacuum = best_angle(drag=False)

    plt.figure(figsize=(8, 5))
    plt.plot([a for a, _ in with_drag], [r / 1000 for _, r in with_drag], label="with drag")
    plt.plot([a for a, _ in without_drag], [r / 1000 for _, r in without_drag], label="without drag")
    plt.axvline(best_drag[0], linestyle="--", color="C0")
    plt.axvline(best_vacuum[0], linestyle="--", color="C1")
    plt.xlabel("launch angle (deg)")
    plt.ylabel("range (km)")
    plt.title("Range vs launch angle")
    plt.legend()
    plt.grid(alpha=0.3)

    os.makedirs(os.path.dirname(filename), exist_ok=True)
    plt.savefig(filename, dpi=150, bbox_inches="tight")
    print(f"saved plot to {filename}")


if __name__ == "__main__":
    angle, rng = best_angle(drag=True)
    print(f"with drag:    best angle = {angle:.1f} deg, range = {rng/1000:.3f} km")
    angle, rng = best_angle(drag=False)
    print(f"without drag: best angle = {angle:.1f} deg, range = {rng/1000:.3f} km")
    plot_range_vs_angle("plots/range_vs_angle.png")
