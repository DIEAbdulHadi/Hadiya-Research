"""Every number in article 011, worked out. Python 3, standard library only."""
import math

c = 299_792_458.0          # speed of light, m/s
a = 6.371e6                # mean Earth radius, m

print("Schumann, ideal cavity: f_n = c/(2 pi a) * sqrt(n(n+1))")
base = c / (2 * math.pi * a)
for n in range(1, 6):
    print(f"  n={n}: {base * math.sqrt(n * (n + 1)):6.2f} Hz")
print("  measured (approx.): 7.83, 14.3, 20.8, 27.3, 33.8 Hz")

print(f"\nwavelength of 7.83 Hz: {c / 7.83 / 1000:,.0f} km; Earth's mean circumference {2 * math.pi * a / 1000:,.0f} km")

R, T, F = 8.314, 310.0, 96485.0
print(f"\nNernst, potassium 28x richer inside, 310 K: {1000 * R * T / F * math.log(1 / 28):.1f} mV")
print(f"rotating field speed, 50 Hz, 4 poles: {120 * 50 / 4:.0f} rpm")

print("\nPower from the planet's own charge (global atmospheric electric circuit):")
area = 4 * math.pi * a ** 2
circuit = 1e3 * 250e3      # about 1 kA flowing under about 250 kV: about 250 MW for the whole planet
per_m2 = circuit / area
print(f"  about {circuit / 1e6:.0f} MW over {area:.2e} m2 = {per_m2:.1e} W per m2")
print(f"  area of planet whose whole share would run a 20 W being: {20 / per_m2 / 1e6:,.0f} km2")
print(f"  solar panel at 20% under 200 W/m2 average sunlight for 20 W: {20 / (200 * 0.2):.1f} m2")
print(f"  brain day: 20 W x 86,400 s = {20 * 86400 / 1e6:.2f} MJ = {20 * 86400 / 3.6e6:.2f} kWh")
