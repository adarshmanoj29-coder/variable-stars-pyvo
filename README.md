# Finding the periods of variable stars with pyVO

Some stars change their brightness in a regular rhythm. This project downloads
years of brightness measurements from the Virtual Observatory with pyVO and finds
that rhythm.

![Folded light curves](results.png)

## Results

| Star | Period found | Period in VSX |
|---|---|---|
| EH Mon | 3.6348 d | 3.63469 d |
| W Mon | about 160 d | 162.8 d |
| GDS_J0651304-064914 | 14.56 d | not listed |
| GDS_J0651421-070509 | 2.045 d | not listed |

VSX is the International Variable Star Index, checked on 30 December 2026. "Not listed"
does not mean new: other catalogues, such as Gaia, still have to be checked.

## How it works

1. Ask the GAVO archive for the r and i band light curves of a star (TAP and ADQL).
2. Search for the period: Lomb-Scargle for smooth changes, box least squares for eclipses.
3. Trust a period only if both bands give the same value.
4. Fold the measurements at that period and check the shape by eye.

## Limits

* The telescope observed about once per night, so one real period can also appear as
  several false ones. Periods shorter than 1.11 days are not searched here.
* GDS_J0651577-071424 stayed undecided: 20.66 d and 0.951 d fit almost equally well.
* The r and i bands were observed at the same time, so they are not fully independent.
* W Mon does not repeat exactly, so its period is only approximate.

## Run it

    pip install pyvo astropy matplotlib pytest
    python variable_stars.py
    pytest

## Data

Bochum Galactic Disk Survey DR2, provided by the GAVO Data Center:
http://dc.g-vo.org/tableinfo/bgds2.lc_all
Reference: https://ui.adsabs.harvard.edu/abs/2026AN....34770087B/abstract
