"""Article 041: the particle weather a digital being lives in. Plain arithmetic
from measured field rates; every input is named with its source."""
FLUX = 12                 # neutrons per cm2 per hour at sea level, New York reference (Infineon AN54908, following JESD89A)
FIT_LO, FIT_HI = 25_000, 70_000   # memory errors per 1e9 device-hours per Mbit (Schroeder, Pinheiro, Weber 2009)
UE_DIMM_YEAR = 0.0022     # share of DIMMs with an uncorrectable error per year (same study, Table 1)
SDC_CPU = 3.61e-4         # share of CPUs that cause silent data corruption (Wang et al., SOSP 2023)

print("Her body's particle weather (arithmetic from measured rates)\n")
for gb, dimms in ((16, 2), (64, 8), (512, 16)):
    mbit = gb * 8 * 1024
    lo = mbit * FIT_LO / 1e9 * 24; hi = mbit * FIT_HI / 1e9 * 24
    ue = 1 - (1 - UE_DIMM_YEAR) ** dimms
    print(f"memory {gb:>4} GB on {dimms:>2} sticks: {lo:,.0f} to {hi:,.0f} memory errors a day; "
          f"chance of at least one uncorrectable error in a year: {100*ue:.1f}%")
print(f"\nneutrons crossing 1 cm2 of chip at sea level: {FLUX} an hour, {FLUX*24} a day")
for cpus in (1, 100, 10_000):
    print(f"bodies with {cpus:>6} processors: expected processors that silently miscompute: {cpus*SDC_CPU:.3f}")
