# Kalendar Kuda data

Malaysian calendar data read by the Kalendar Kuda app: public holidays by state, Hijri and Tamil month starts, school holidays, race days and prayer zones.

To publish a change, edit `calendar.json` and increase `version`. Then run `python3 ics.py`, which rewrites the calendars people subscribe to in `ics/`. Apps ignore a file whose version is not higher than the one they have.

Dates marked `tentative` depend on official announcements. This is not an official source.
