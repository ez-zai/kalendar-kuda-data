"""Writes ics/<STATE>.ics from calendar.json. Run after every change: python3 ics.py"""
import json, pathlib
from datetime import date, timedelta

STATES = {"KUL": "Kuala Lumpur", "LBN": "Labuan", "PJY": "Putrajaya", "JHR": "Johor", "KDH": "Kedah", "KTN": "Kelantan", "MLK": "Melaka", "NSN": "Negeri Sembilan",
          "PHG": "Pahang", "PRK": "Perak", "PLS": "Perlis", "PNG": "Pulau Pinang", "SBH": "Sabah", "SWK": "Sarawak", "SGR": "Selangor", "TRG": "Terengganu"}

def fold(line):  # lines may hold at most 75 bytes; names here are ASCII
    assert line.isascii(), line
    return "\r\n ".join(line[i:i + 73] for i in range(0, len(line), 73))

data = json.loads(pathlib.Path("calendar.json").read_text())
stamp = data["updated"].replace("-", "") + "T000000Z"
pathlib.Path("ics").mkdir(exist_ok=True)
for code, name in STATES.items():
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Kalendar Kuda//Cuti//MS", "CALSCALE:GREGORIAN", f"X-WR-CALNAME:Cuti {name}", "REFRESH-INTERVAL;VALUE=DURATION:P1D", "X-PUBLISHED-TTL:P1D"]
    seen = set()
    for h in data["holidays"]:
        if not "2026-12" <= h["date"] < data["anggaranDari"]:      # subscribers get official years only
            continue
        if "*" not in h["states"] and code not in h["states"]:
            continue
        day = date.fromisoformat(h["date"])
        kind = "Kelepasan am wajib" if h.get("mandatory") else "Kelepasan am pilihan"
        # The id leaves out the day, so a moved holiday moves in people's calendars too.
        uid = f'{code}-{day.year}-{h["name"]}'.replace(" ", "-")
        if uid in seen: uid += f"-{day.month}"
        seen.add(uid)
        out += ["BEGIN:VEVENT", f"UID:{uid}@kalendar-kuda", f"DTSTAMP:{stamp}", f"SEQUENCE:{data['version'] % 10**6}", f"DTSTART;VALUE=DATE:{day:%Y%m%d}", f"DTEND;VALUE=DATE:{day + timedelta(1):%Y%m%d}",
                "SUMMARY:" + h["name"].replace(",", "\\,") + (" *" if h.get("tentative") else ""),
                "DESCRIPTION:" + kind + (". Tertakluk kepada pengisytiharan rasmi." if h.get("tentative") else "."), "TRANSP:TRANSPARENT", "END:VEVENT"]
    pathlib.Path(f"ics/{code}.ics").write_bytes(("\r\n".join(map(fold, out + ["END:VCALENDAR"])) + "\r\n").encode())
