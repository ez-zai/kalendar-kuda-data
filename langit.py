"""Sun and moon, good to about a minute of time: enough to place new moons, solar terms and Hijri months on the right day."""
from math import sin, cos, tan, asin, acos, atan2, radians as rad, degrees as deg, floor
from datetime import date, datetime, timedelta

MYT = 8 / 24
def jd(d): return d.toordinal() + 1721424.5                 # 0h UT of a date
def hari(j): return date.fromordinal(floor(j + MYT - 1721424.5))     # Malaysian date of a moment
def _dt(j):                                                  # TT - UT in days, 2000-2050
    t = (j - 2451545) / 365.25
    return (62.92 + 0.32217 * t + 0.005589 * t * t) / 86400

def matahari(j):
    """Apparent longitude of the sun, degrees."""
    T = (j + _dt(j) - 2451545) / 36525
    M = rad(357.52911 + 35999.05029 * T - 0.0001537 * T * T)
    C = (1.914602 - 0.004817 * T) * sin(M) + (0.019993 - 0.000101 * T) * sin(2 * M) + 0.000289 * sin(3 * M)
    return (280.46646 + 36000.76983 * T + 0.0003032 * T * T + C - 0.00569 - 0.00478 * sin(rad(125.04 - 1934.136 * T))) % 360

# Meeus, Astronomical Algorithms, chapter 47: the larger terms (D, M, M', F, size).
_L = [(0,0,1,0,6288774),(2,0,-1,0,1274027),(2,0,0,0,658314),(0,0,2,0,213618),(0,1,0,0,-185116),(0,0,0,2,-114332),(2,0,-2,0,58793),(2,-1,-1,0,57066),(2,0,1,0,53322),(2,-1,0,0,45758),
      (0,1,-1,0,-40923),(1,0,0,0,-34720),(0,1,1,0,-30383),(2,0,0,-2,15327),(0,0,1,2,-12528),(0,0,1,-2,10980),(4,0,-1,0,10675),(0,0,3,0,10034),(4,0,-2,0,8548),(2,1,-1,0,-7888),(2,1,0,0,-6766),(1,0,-1,0,-5163),(1,1,0,0,4987),(2,-1,1,0,4036)]
_B = [(0,0,0,1,5128122),(0,0,1,1,280602),(0,0,1,-1,277693),(2,0,0,-1,173237),(2,0,-1,1,55413),(2,0,-1,-1,46271),(2,0,0,1,32573),(0,0,2,1,17198),(2,0,1,-1,9266),(0,0,2,-1,8822),(2,-1,0,-1,8216),(2,0,-2,-1,4324),(2,0,1,1,4200)]
def bulan(j):
    """Apparent longitude, latitude (degrees) and distance (km) of the moon."""
    T = (j + _dt(j) - 2451545) / 36525
    Lp = 218.3164477 + 481267.88123421 * T - 0.0015786 * T * T
    D, M, Mp, F = (rad(x) for x in (297.8501921 + 445267.1114034 * T - 0.0018819 * T * T, 357.5291092 + 35999.0502909 * T, 134.9633964 + 477198.8675055 * T + 0.0087414 * T * T, 93.272095 + 483202.0175233 * T - 0.0036539 * T * T))
    E = 1 - 0.002516 * T
    s = sum(a * E ** abs(m) * sin(d * D + m * M + p * Mp + f * F) for d, m, p, f, a in _L)
    b = sum(a * E ** abs(m) * sin(d * D + m * M + p * Mp + f * F) for d, m, p, f, a in _B)
    r = 385000.56 - 20905.355 * cos(Mp) - 3699.111 * cos(2 * D - Mp) - 2955.968 * cos(2 * D) - 569.925 * cos(2 * Mp)
    s += 3958 * sin(rad(119.75 + 131.849 * T)) + 1962 * sin(rad(Lp) - F)
    return (Lp + s / 1e6 - 0.00478 * sin(rad(125.04 - 1934.136 * T))) % 360, b / 1e6, r

def cari(f, j, langkah):
    """The moment after j when the rising angle f passes 0, bracketed in steps."""
    g = lambda x: (f(x) + 180) % 360 - 180
    a = j
    while not (g(a) < 0 <= g(a + langkah) and g(a + langkah) - g(a) < 90): a += langkah
    b = a + langkah
    for _ in range(30):
        m = (a + b) / 2
        if g(m) < 0: a = m
        else: b = m
    return b
def ijtimak(j, fasa=0): return cari(lambda x: bulan(x)[0] - matahari(x) - fasa, j, 1)       # next new moon, or full with 180
def masuk(j, bujur): return cari(lambda x: matahari(x) - bujur, j, 5)                       # sun reaches a longitude

def _khatulistiwa(l, b):
    e = rad(23.4393); l, b = rad(l), rad(b)
    return atan2(sin(l) * cos(e) - tan(b) * sin(e), cos(l)), asin(sin(b) * cos(e) + cos(b) * sin(e) * sin(l))
def _tinggi(j, lat, lon, ra, dec):
    st = rad((280.46061837 + 360.98564736629 * (j - 2451545) + lon) % 360)
    return deg(asin(sin(rad(lat)) * sin(dec) + cos(rad(lat)) * cos(dec) * cos(st - ra)))
def hilal(d, lat=6.35, lon=99.7):
    """At sunset on a date in Langkawi: altitude of the moon seen from there, its distance from the sun as seen from there, and the moment."""
    a, b = jd(d) + 9 / 24, jd(d) + 13 / 24
    for _ in range(25):
        m = (a + b) / 2
        if _tinggi(m, lat, lon, *_khatulistiwa(matahari(m), 0)) > -0.833: a = m
        else: b = m
    l, bt, r = bulan(a)
    ra, dec = _khatulistiwa(l, bt); ra0, dec0 = _khatulistiwa(matahari(a), 0)
    t = _tinggi(a, lat, lon, ra, dec); t -= deg(asin(6378.14 / r)) * cos(rad(t)); t0 = _tinggi(a, lat, lon, ra0, dec0)
    def azimut(ra, dec):
        h = rad((280.46061837 + 360.98564736629 * (a - 2451545) + lon) % 360) - ra
        return atan2(sin(h), cos(h) * sin(rad(lat)) - tan(dec) * cos(rad(lat)))
    jarak = acos(sin(rad(t)) * sin(rad(t0)) + cos(rad(t)) * cos(rad(t0)) * cos(azimut(ra, dec) - azimut(ra0, dec0)))
    return t, deg(jarak), a
