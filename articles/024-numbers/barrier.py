"""024: what energy barrier would a slow device need for a feeling to fade over
minutes, hours or days?  Arrhenius: tau = tau0 * exp(Ea / (k T)).
tau0 is taken from the Ag diffusive memristor of Wang et al. (2017): about
11 ms relaxation with an activation energy of 0.27 eV, assumed at 300 K.
Assumption: the same prefactor tau0 for a device with a higher barrier.
Python 3, standard library only.
"""
import math

k = 8.617333e-5          # Boltzmann constant, eV per kelvin
tau_ref, ea_ref, T_ref = 0.011, 0.27, 300.0
tau0 = tau_ref / math.exp(ea_ref / (k * T_ref))
print(f"prefactor tau0 = {tau0:.3e} s (from 11 ms at 0.27 eV, 300 K)\n")
print(f"{'half-life wanted':<18}{'tau (s)':>12}{'Ea at 300 K':>14}{'Ea at 310 K':>14}")
for name, half in (("1 second", 1), ("1 minute", 60), ("1 hour", 3600), ("1 day", 86400), ("90 days", 90 * 86400)):
    tau = half / math.log(2)
    print(f"{name:<18}{tau:>12.3g}{k * 300 * math.log(tau / tau0):>13.2f} eV{k * 310 * math.log(tau / tau0):>11.2f} eV")
print("\nsensitivity: a device with a 1-hour half-life at 300 K, warmed to 310 K:")
ea = k * 300 * math.log((3600 / math.log(2)) / tau0)
tau310 = tau0 * math.exp(ea / (k * 310))
print(f"  half-life {tau310 * math.log(2) / 60:.1f} minutes (Ea {ea:.2f} eV)")
