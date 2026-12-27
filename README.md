# Kalendar Dinding data

Malaysian calendar data read by the Kalendar Dinding app: public holidays by state, Hijri and Tamil month starts, school holidays, race days and prayer zones.

To publish a change, edit `calendar.json` and increase `version`. Then run `python3 ics.py`, which rewrites the calendars people subscribe to in `ics/`. Apps ignore a file whose version is not higher than the one they have.

`tahun.py` fills in the years around the official ones: past holidays from `lalu.txt`, later years worked out with `langit.py` (sun and moon positions). Months from `anggaranDari` on are estimates, not announcements. `python3 tahun.py uji` works out known years and shows where the result differs.

Dates marked `tentative` depend on official announcements. This is not an official source.
