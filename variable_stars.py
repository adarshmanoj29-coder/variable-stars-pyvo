"""Find the periods of variable stars in the Bochum Galactic Disk Survey with pyVO."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pyvo
from astropy.timeseries import BoxLeastSquares, LombScargle

TAP_URL = "http://dc.g-vo.org/tap"
STARS = [  # name, ra, dec, search radius in arcsec, method
    ("EH Mon", 103.03654, -7.06476, 1, "eclipse"),
    ("GDS_J0651304-064914", 102.87676, -6.82072, 1, "wave"),
    ("GDS_J0651421-070509", 102.92556, -7.08594, 1, "wave"),
    ("W Mon", 103.08800, -7.14728, 3, "wave"),
]


def get_light_curves(ra, dec, radius=1):
    """Return {"r": (times, magnitudes), "i": (times, magnitudes)} for one star."""
    rows = pyvo.dal.TAPService(TAP_URL).search(
        "SELECT ssa_bandpass, mjds, mags FROM bgds2.lc_all"
        f" WHERE DISTANCE({ra}, {dec}, ra, dec) < {radius}/3600. AND nobs > 120")
    curves = {}
    for row in rows:
        name = str(row["ssa_bandpass"])
        band = "r" if " r" in name else "i" if " i" in name else None
        if band is None:
            continue
        t, m = (np.ma.filled(np.ma.asarray(row[c], dtype=float), np.nan)
                for c in ("mjds", "mags"))
        ok = np.isfinite(t) & np.isfinite(m)
        if band not in curves or ok.sum() > len(curves[band][0]):
            curves[band] = (t[ok], m[ok])
    return curves


def wave_period(t, m, shortest=1.11, longest=200):
    """Period of a smooth variation, from a Lomb-Scargle periodogram."""
    freqs = np.arange(1 / longest, 1 / shortest, 2e-5)
    return 1 / freqs[np.argmax(LombScargle(t, m).power(freqs))]


def eclipse_period(t, m, shortest=1.11, longest=15):
    """Period of an eclipsing star, from a box least squares search."""
    periods = 1 / np.arange(1 / longest, 1 / shortest, 1e-5)
    # an eclipse makes the magnitude go up, so the sign is flipped
    bls = BoxLeastSquares(t, -(m - np.median(m)))
    return periods[np.argmax(bls.power(periods, [0.1, 0.2, 0.3], objective="snr").power)]


def main():
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    for ax, (name, ra, dec, radius, method) in zip(axes.ravel(), STARS):
        curves = get_light_curves(ra, dec, radius)
        finder = eclipse_period if method == "eclipse" else wave_period
        found = {band: finder(*curves[band]) for band in "ri"}
        print(f"{name}: r {found['r']:.4f} d, i {found['i']:.4f} d")
        for band, colour in (("r", "tab:red"), ("i", "black")):
            t, m = curves[band]
            phase = (t / found["r"]) % 1
            ax.plot(np.r_[phase, phase + 1], np.tile(m - np.median(m), 2), ".",
                    color=colour, label=band)
        ax.invert_yaxis()
        ax.set(title=f"{name}, P = {found['r']:.3f} d", xlabel="Phase",
               ylabel="Magnitude minus median")
        ax.legend()
    fig.tight_layout()
    fig.savefig("results.png", dpi=110)
    print("saved results.png")


if __name__ == "__main__":
    main()
