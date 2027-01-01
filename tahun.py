"""Fills calendar.json with the years around the official ones. Run after editing it, before ics.py: python3 tahun.py

Official months (RASMI) are never touched. Past holidays come from lalu.txt. Later years are worked out with langit.py, following the
rules the official 2027 list shows, and every date that depends on the moon, a ruler or a declaration is marked tentative."""
import json, pathlib, re, sys
from datetime import date, timedelta
from langit import jd, hari, matahari, bulan, cari, ijtimak, masuk, hilal

RASMI, DARI, HINGGA = ("2026-12", "2027-12"), 2024, 2035
STATES = "KUL LBN PJY JHR KDH KTN MLK NSN PHG PRK PLS PNG SBH SWK SGR TRG".split()
TERMS = "立春 雨水 惊蛰 春分 清明 谷雨 立夏 小满 芒种 夏至 小暑 大暑 立秋 处暑 白露 秋分 寒露 霜降 立冬 小雪 大雪 冬至 小寒 大寒".split()
sehari = timedelta(1)
rasmi = lambda iso: RASMI[0] <= iso[:7] <= RASMI[1]
sidereal = lambda j: matahari(j) - 23.853 - (j - 2451545) / 365.25 * 0.013969       # Lahiri

def awal_hijri(n):
    """First day of the Hijri month after a conjunction: moon 3 degrees up and 6.4 from the sun at sunset (MABIMS).
    The distance here is seen from the ground, where 6.3 fits every month JAKIM has published for 2024-2027."""
    d = hari(n)
    while True:
        t, jarak, senja = hilal(d)
        d += sehari
        if senja > n and t >= 3 and jarak >= 6.3: return d
def hijri():
    out, n, y, m = [], ijtimak(jd(date(2023, 11, 10))), 1445, 5        # 1 Jamadilawal 1445 followed the new moon of 13 November 2023
    while True:
        s = awal_hijri(n)
        if s > date(HINGGA + 1, 1, 1): return out
        out.append({"start": str(s), "year": y, "month": m}); n = ijtimak(n + 1); y, m = (y + 1, 1) if m == 12 else (y, m + 1)
def tamil():
    out = []
    for y in range(DARI - 1, HINGGA + 1):
        for m in range(1, 13):      # the month starts on the day the sun enters the sign, or the next if it does so late in the evening
            j = cari(lambda x: sidereal(x) - (m - 1) * 30, jd(date(y, 4, 5)) + (m - 1) * 30.2, 4)
            out.append({"start": str(hari(j + 2.5 / 24)), "month": m})
    return out
def terma():
    out, j = [], jd(date(DARI - 1, 12, 15))
    while True:
        i = int(((matahari(j) - 315) % 360) // 15 + 1) % 24
        j = masuk(j, (315 + 15 * i) % 360) + 1
        if hari(j) > date(HINGGA + 1, 1, 1): return out
        out.append({"date": str(hari(j - 1)), "name": TERMS[i]})

def paskah(y):
    a, b, c = y % 19, y // 100, y % 100
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    l = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7
    k = h + l - 7 * ((a + 11 * h + 22 * l) // 451) + 114
    return date(y, k // 31, k % 31 + 1)
def ke(y, bulan_, hari_, n):
    """The nth given weekday (0 = Monday) of a month."""
    d = date(y, bulan_, 1); return d + timedelta((hari_ - d.weekday()) % 7 + 7 * (n - 1))
def baharu_cina(y):
    h, n = hari(masuk(jd(date(y, 2, 10)), 330)), ijtimak(jd(date(y, 1, 15)))
    while hari(ijtimak(n + 1)) <= h or hari(n) < date(y, 1, 21): n = ijtimak(n + 1)      # never before 21 January, as in 2034
    return hari(n)
def thaipusam(y):
    full = ijtimak(cari(lambda x: sidereal(x) - 270, jd(date(y, 1, 5)), 4), 180)
    if hari(full) < date(y, 1, 15): full = ijtimak(full + 5, 180)
    pusam = cari(lambda x: bulan(x)[0] - matahari(x) + sidereal(x) - 93.333, full - 4, 1)
    return min(hari(pusam - 7.4 / 24) + sehari, hari(full - 7.5 / 24))
def wesak(y):
    n = ijtimak(jd(date(y, 4, 10)))
    while hari(n) + timedelta(14) < date(y, 5, 4): n = ijtimak(n + 1)
    return hari(n) + timedelta(14)
def deepavali(y):
    baru = ijtimak(cari(lambda x: sidereal(x) - 180, jd(date(y, 10, 10)), 4))
    return hari(cari(lambda x: bulan(x)[0] - matahari(x) - 336, baru - 3, 1) - 5 / 24) + sehari

def cuti(y, contoh, h):
    """One year of holidays, by the pattern of the official year."""
    isl = lambda m, d: [date.fromisoformat(x["start"]) + timedelta(d - 1) for x in h if x["month"] == m and (date.fromisoformat(x["start"]) + timedelta(d - 1)).year == y]
    tetap = {"Tahun Baharu", "Tahun Baharu Cina", "Tahun Baharu Cina (Hari Kedua)", "Hari Pekerja", "Hari Kebangsaan", "Hari Malaysia", "Hari Krismas", "Christmas Eve", "Good Friday", "Hari Wilayah Persekutuan", "Hari Kemerdekaan Sarawak", "Pesta Kaamatan", "Pesta Kaamatan (Hari Kedua)", "Hari Gawai Dayak", "Hari Gawai Dayak (Hari Kedua)"}
    gerak = {"Tahun Baharu Cina": [baharu_cina(y)], "Tahun Baharu Cina (Hari Kedua)": [baharu_cina(y) + sehari], "Hari Thaipusam": [thaipusam(y)], "Good Friday": [paskah(y) - 2 * sehari], "Hari Wesak": [wesak(y)], "Hari Deepavali": [deepavali(y)],
             "Israk dan Mikraj": isl(7, 27), "Awal Ramadan": isl(9, 1), "Hari Nuzul Al-Quran": isl(9, 17), "Hari Raya Puasa": isl(10, 1), "Hari Raya Puasa (Hari Kedua)": isl(10, 2), "Hari Raya Puasa (Hari Ketiga)": isl(10, 3), "Hari Arafah": isl(12, 9), "Hari Raya Qurban": isl(12, 10), "Hari Raya Qurban (Hari Kedua)": isl(12, 11),
             "Awal Muharam (Maal Hijrah)": isl(1, 1), "Hari Hol Almarhum Sultan Iskandar": isl(2, 6), "Maulidur Rasul": isl(3, 12), "Hari Keputeraan Rasmi Yang di-Pertuan Agong": [ke(y, 6, 0, 1)], "Hari Keputeraan Sultan Kedah": [ke(y, 6, 6, 3)], "Hari Jadi Yang di-Pertua Negeri Pulau Pinang": [ke(y, 7, 5, 2)],
             "Hari Jadi Yang di-Pertua Negeri Sarawak": [ke(y, 10, 5, 2)], "Hari Keputeraan Sultan Perak": [ke(y, 11, 4, 1)]}
    out = []
    for nama, c in contoh.items():
        if c.get("replacement") or nama == "Cuti Peristiwa": continue
        for d in gerak.get(nama) or [date(y, int(c["date"][5:7]), int(c["date"][8:]))]:
            out.append({**{k: v for k, v in c.items() if k != "tentative"}, "date": str(d), "name": nama, **({} if nama in tetap else {"tentative": True})})
    out.sort(key=lambda x: x["date"])
    # A holiday on the weekly rest day moves to the next free day. Kelantan and Terengganu give one for
    # Saturdays, Kedah only for Fridays (its 2026 notice), which goes past the Saturday to Sunday.
    ganti = {}
    for s in STATES:
        ada = {x["date"] for x in out if s in x["states"] or x["states"] == ["*"]}; rehat = {"KTN": 5, "TRG": 5, "KDH": 4}.get(s, 6)
        for x in list(out):
            d = date.fromisoformat(x["date"])
            if not (s in x["states"] or x["states"] == ["*"]) or d.weekday() != rehat: continue
            while str(d) in ada or (s == "KDH" and d.weekday() == 5): d += sehari
            if d.year == y: ada.add(str(d)); ganti.setdefault((str(d), re.sub(r" \(.*", "", x["name"]), bool(x.get("mandatory"))), []).append(s)
    return out + [{"date": d, "name": "Cuti Ganti " + n, "states": s, "short": "Cuti Ganti", "tentative": True, "replacement": True, **({"mandatory": True} if m else {})} for (d, n, m), s in ganti.items()]

def bina(data):
    h = hijri()
    contoh = {re.sub(r" 2027$", "", x["name"]): x for x in data["holidays"] if x["date"].startswith("2027")}
    baharu = []
    for baris in pathlib.Path("lalu.txt").read_text().splitlines():
        if not baris or baris[0] == "#": continue
        d, nama, s = baris.split("|")
        s = ["*"] if s == "*" else [x for x in STATES if x not in s[1:].split(",")] if s[0] == "-" else s.split(",")
        asal = {k: v for k, v in contoh.get(nama, {}).items() if k in ("short", "art", "mandatory")}
        if nama.startswith("Cuti Ganti"): asal = {"short": "Cuti Ganti", "replacement": True}
        baharu.append({"date": d, "name": nama, "states": s, **asal})
    for y in range(int(RASMI[1][:4]) + 1, HINGGA + 1): baharu += cuti(y, contoh, h)
    islam = [("Israk dan Mikraj", 7, 27), ("Awal Ramadan", 9, 1), ("Nuzul Al-Quran", 9, 17), ("Hari Raya Aidilfitri", 10, 1), ("Awal Zulhijjah", 12, 1), ("Hari Arafah", 12, 9), ("Hari Raya Aidiladha", 12, 10), ("Maal Hijrah", 1, 1), ("Maulidur Rasul", 3, 12)]
    peristiwa = [{"date": str(date.fromisoformat(x["start"]) + timedelta(d - 1)), "name": n} for x in h for n, m, d in islam if x["month"] == m]
    dalam = lambda iso: f"{DARI}-01-01" <= iso <= f"{HINGGA}-12-31"
    def gabung(kunci, baru):
        # Months begun before the official part, or after it, are ours; the rest is as published.
        asal = [x for x in data[kunci] if rasmi(x.get("start") or x["date"])]
        data[kunci] = sorted(asal + [x for x in baru if not rasmi(x.get("start") or x["date"])], key=lambda x: x.get("start") or x["date"])
    gabung("hijri", h); gabung("tamil", tamil()); gabung("terms", terma())
    gabung("islam", [x for x in peristiwa if dalam(x["date"])]); gabung("holidays", baharu)
    data["from"], data["to"], data["anggaranDari"] = f"{DARI}-01", f"{HINGGA}-12", f"{int(RASMI[1][:4]) + 1}-01"

if __name__ == "__main__":
    data = json.loads(pathlib.Path("calendar.json").read_text())
    if "uji" in sys.argv:       # work out the official year too, and show where the two differ
        contoh = {re.sub(r" 2027$", "", x["name"]): x for x in data["holidays"] if x["date"].startswith("2027")}
        sen = lambda l: {(x["date"], re.sub(r" 2027$", "", x["name"]), s) for x in l for s in (STATES if x["states"] == ["*"] else x["states"])}
        a, b = sen([x for x in data["holidays"] if x["date"].startswith("2027")]), sen(cuti(2027, contoh, hijri()))
        print("only official:", sorted(a - b)); print("only worked out:", sorted(b - a), len(a & b), "same")
        lalu = [l.split("|") for l in pathlib.Path("lalu.txt").read_text().splitlines() if l[0] != "#"]
        for y in (2024, 2025, 2026):
            k = {n: d for d, n, _ in lalu if d.startswith(str(y))}
            print(y, [(n, k[n], x["date"]) for x in cuti(y, contoh, hijri()) if (n := x["name"]) in k and not x.get("replacement") and k[n] != x["date"]])
        print([(x["start"], y["start"]) for x in data["hijri"] for y in hijri() if (x["month"], x["year"]) == (y["month"], y["year"]) and x["start"] != y["start"]], [x["start"] for x in tamil() if RASMI[0] <= x["start"][:7] <= RASMI[1] and x not in data["tamil"]])
    else:
        bina(data)
        baris = lambda v: "[\n    " + ",\n    ".join(json.dumps(x, ensure_ascii=False) for x in v) + "\n  ]" if isinstance(v, list) else json.dumps(v, ensure_ascii=False)
        pathlib.Path("calendar.json").write_text("{\n  " + ",\n  ".join(f'"{k}": {baris(v)}' for k, v in data.items()) + "\n}\n")
