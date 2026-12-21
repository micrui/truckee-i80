#!/usr/bin/env python3
"""Daily PeMS pull: yesterday's District 3 five-minute station file, filtered to
the I-80 Truckee/Donner segment and aggregated to hourly per-station rows.

Caltrans rebuilt PeMS in November 2026: pems.dot.ca.gov is now a public
download site (no account, no login) and the clearinghouse files live under
/feeds/clhouse/ with the same filenames as before. This script fetches the
station_5min file directly. The CHP incident feed (chp_incidents_day) was not
carried over to the new site; the incident series in data/chp/ ends with the
old clearinghouse on 2026-11-16 and this script no longer pulls it.

No credentials. Standard library only. Runs from GitHub Actions.
"""
import csv, datetime, gzip, io, os, sys, urllib.request

BASE = "https://pems.dot.ca.gov"
UA = "Mozilla/5.0 (truckee-i80 public records; github.com/micrui/truckee-i80)"
TZ = datetime.timezone(datetime.timedelta(hours=-8))  # PeMS files are local standard time days


def fetch(url, timeout=300):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def station_5min_url(day):
    return (f"{BASE}/feeds/clhouse/d03/{day.year}/{day.month:02d}/text/"
            f"station_5min/d03_text_station_5min_{day.strftime('%Y_%m_%d')}.txt.gz")


def pull_day(day, ids):
    out_path = f"data/pems/hourly/{day.isoformat()}.csv"
    if os.path.exists(out_path):
        return False
    try:
        raw = fetch(station_5min_url(day))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print(f"5-min file for {day} not posted yet")
            return False
        raise
    print(f"{day}: downloaded {len(raw):,} bytes")
    # aggregate: (station, direction, lane_type, hour) -> [veh, flow-weighted speed sum]
    agg = {}
    for line in gzip.open(io.BytesIO(raw), "rt"):
        p = line.split(",")
        if p[1] not in ids:
            continue
        hour = p[0][11:13]
        flow = float(p[9]) if p[9] else 0.0
        speed = float(p[11]) if len(p) > 11 and p[11] else None
        key = (p[1], p[4], p[5], hour)
        a = agg.setdefault(key, [0.0, 0.0, 0.0])
        a[0] += flow
        if speed is not None and flow > 0:
            a[1] += speed * flow
            a[2] += flow
    if not agg:
        print(f"{day}: file held no rows for the corridor stations; not writing")
        return False
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "station", "dir", "lane_type", "hour", "vehicles", "avg_speed_mph"])
        for (sid, d, lt, hr), (veh, spsum, spflow) in sorted(agg.items()):
            w.writerow([day.isoformat(), sid, d, lt, hr, int(veh),
                        round(spsum / spflow, 1) if spflow else ""])
    print(f"wrote {out_path}: {len(agg)} station-hour rows")
    return True


def main():
    ids = set(open("config/truckee_stations.txt").read().split())
    yesterday = (datetime.datetime.now(TZ) - datetime.timedelta(days=1)).date()
    if "--backfill" in sys.argv:
        # Re-pull every missing day from the first gap to yesterday.
        day = datetime.date.fromisoformat(sys.argv[sys.argv.index("--backfill") + 1])
        while day <= yesterday:
            pull_day(day, ids)
            day += datetime.timedelta(days=1)
        return
    if not pull_day(yesterday, ids):
        if os.path.exists(f"data/pems/hourly/{yesterday.isoformat()}.csv"):
            print("already present for", yesterday)


if __name__ == "__main__":
    main()
