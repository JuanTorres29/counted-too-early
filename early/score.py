"""Compare the forecasts with the database, once their dates have come.

    python -m early.data aiid FOLDER 2027-01-25      with the weekly backup closest to the date
    python -m early.score
"""
from .backtest import RESULTS
from .curve import month_start
from .data import aiid, day, iso, read


def main():
    record = aiid()
    for r in read("forecast.csv", RESULTS):
        year, on = int(r["year"]), day(r["on"])
        words = f"{year} on {r['on']}: expected {r['expected']}, between {r['low']} and {r['high']}"
        if record.last < on - 4:
            print(f"{words}. Not yet: the data are from {iso(record.last)}")
            continue
        shown = record.count(month_start(year, 1), month_start(year + 1, 1), on)
        inside = int(r["low"]) <= shown <= int(r["high"])
        print(f"{words}. It shows {shown:.0f}: {'inside' if inside else 'outside'} the range")


if __name__ == "__main__":
    main()
