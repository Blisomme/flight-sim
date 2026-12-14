# 3D Rocket Trajectory Simulator

A 3D point-mass rocket flight simulator with a hand-written adaptive **Runge–Kutta–Fehlberg (RKF45)** integrator, verified against analytic solutions, and used to find the **best launch angle** and the **least fuel needed to reach a target**.

The simulator and integrator are written from scratch in pure Python. They use no NumPy or SciPy, only the standard library (matplotlib is used for plots only).

![Range vs launch angle](plots/range_vs_angle.png)

## Results

### Best launch angle

| Case | Best angle | Max range |
|---|---|---|
| With air drag | **46.9°** | 1.72 km |
| Without drag | **52.8°** | 4.06 km |

- **The no-drag optimum is not 45°.** The textbook 45° assumes the projectile gets all its speed instantly. This rocket burns for 13 s with a fixed thrust direction, and gravity bends its path downwards during the burn, so it has to aim higher.
- **Drag lowers the optimum.** A lower trajectory spends less time climbing through air that slows it down.

### Least fuel to reach a target

`least_fuel.py` finds the smallest fuel mass whose best launch angle still reaches a given distance.

| Target | Least fuel | Launch angle |
|---|---|---|
| 10 km | **37.62 kg** | 45.7° |
| 100 km | unreachable | — |

The best angle **changes with fuel**: 51° with 2 kg, 44° with 15 kg, 77° with 90 kg. A heavily fuelled rocket has a low thrust-to-weight ratio, so it must aim steeply just to climb. Above about 102 kg of fuel it can't lift off at all, which caps the range at about 22 km.

## Verification

Each test switches off parts of the physics until the problem has an exact textbook answer, then compares the simulator against it. Run them with `py verification.py`.

| Test | What it checks | Relative error |
|---|---|---|
| Rocket equation | No gravity or drag: final speed = vₑ·ln(m₀/m₁) | 5.8 × 10⁻¹⁵ |
| Energy conservation | Unpowered coast with no drag: kinetic + potential energy stays constant over the whole flight | 3.6 × 10⁻¹⁶ |
| Terminal velocity | Fall with constant gravity and air density: v(t) = vₜ·tanh(g·t/vₜ) | 9.7 × 10⁻¹⁶ |
| Convergence order | Fixed step size, halved repeatedly: the error should shrink like h⁵ | measured order **4.96–4.98** (expected 5) |

Errors around 10⁻¹⁵ are the limit of double-precision arithmetic. The convergence test confirms the integrator really is 5th order, which a typo in any of its 30+ coefficients would break.

**A bug these tests caught:** the rocket-equation test first came out at a relative error of 6.2 × 10⁻⁵. The cause was that thrust was applied for the *whole* step in which the fuel ran out. The fix shortens that step so it ends exactly at burnout, after which the error dropped to 5.8 × 10⁻¹⁵.

## What the simulator models

- **Gravity:** inverse-square, towards the centre of a spherical Earth
- **Atmosphere:** International Standard Atmosphere (ISA), 7 layers with temperature, pressure and density
- **Drag:** ½·ρ·v²·C_d·A, opposite to the velocity
- **Thrust:** momentum thrust plus pressure thrust, A_e·(P_e − P_ambient), so the rocket gains thrust as the air thins
- **Mass:** decreases as fuel burns
- **Landing:** detected when the rocket returns to the surface, with the touchdown point interpolated within the last step

### The integrator

RKF45 samples the motion at six points inside each time step and combines them in two ways, giving a 4th-order and a 5th-order answer. The gap between them estimates the error:

- **Small gap:** the step is accepted and the next one may be larger.
- **Large gap:** the step is rejected and retried smaller.

The new step size is `h_new = 0.9 · h · (tolerance / error)^(1/5)`. The exponent 1/5 comes from the step error scaling like h⁵. The 5th-order answer is the one kept.

## Rocket parameters

| Parameter | Value |
|---|---|
| Dry mass | 100 kg |
| Fuel | 6.56 kg (burn rate 0.5 kg/s → 13.1 s burn) |
| Exhaust velocity vₑ | 3000 m/s |
| Drag coefficient C_d / reference area A | 1.5 / 0.1 m² |
| Nozzle exit area A_e / exit pressure P_e | 0.01 m² / 150 kPa |

## How to run

```
pip install -r requirements.txt

py verification.py           # run the four verification tests
py angle_optimiser.py        # best launch angle, saves plots/range_vs_angle.png
py least_fuel.py 10          # least fuel to reach 10 km
py TrajectorySim.py          # single flight; asks for elevation and azimuth, writes logs/
py plot3d.py                 # plot that flight in 3D
```

## Files

| File | Purpose |
|---|---|
| `TrajectorySim.py` | Physics models (Earth, atmosphere, rocket) and the RKF45 simulation |
| `verification.py` | Analytic verification tests |
| `angle_optimiser.py` | Range-maximising launch angle |
| `least_fuel.py` | Minimum fuel to reach a target distance |
| `plot3d.py` | 3D plot of a logged flight |
| `prior versions/` | Earlier 2D and 3D versions, kept to show how the project developed |

## Limitations and next steps

- **Non-rotating Earth.** There's no Coriolis effect and no free eastward speed at launch. Because the Earth model is spherically symmetric and doesn't rotate, only the distance to a target matters, not its direction.
- **Fixed thrust direction.** Real rockets follow a pitch programme or gravity turn.
- **Single stage.** Long-range flights would need staging.
- **The atmosphere's top layer isn't capped.** Standard ISA ends at 86 km, but the model keeps extending its top layer upwards, and above about 178 km the temperature formula goes negative. This doesn't affect the results above, whose flights stay far lower, but it must be capped before long-range runs.
- **Error control uses one absolute tolerance** for both positions (m) and velocities (m/s). A per-variable relative tolerance would be more robust.
- **Step-size floor.** If a step fails even at the minimum step size, the loop doesn't yet have a way out.
