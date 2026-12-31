#!/usr/bin/env python3
"""Sync AMTS Catania Linea D GTFS schedule & service alerts into a compact JSON feed.

Fetches the official AMTS Catania GTFS static archive (IODL v2.0):
  https://www.amts.ct.it/GTFS/AMTCT.zip
and recent AMTS WordPress notices mentioning Linea D / Plaia:
  https://www.amts.ct.it/wp-json/wp/v2/posts?search=Linea+D&per_page=3

Extracts ONLY Route D trips serving:
  - stop_id "1053" — Kennedy Ovest (3) (82m, arriving at Lido Azzurro)
  - stop_id "1131" — Kennedy Est (18)  (35m, returning to Catania Centrale / center)

Outputs a compact (~2–5 KB) static JSON file at data/amts-linea-d.json.
Zero third-party Python dependencies (standard library only).
"""

from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import html
import io
import json
import re
import statistics
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

GTFS_URL = "https://www.amts.ct.it/GTFS/AMTCT.zip"
WP_ALERTS_URL = "https://www.amts.ct.it/wp-json/wp/v2/posts?search=Linea+D&per_page=3"
USER_AGENT = "LidoAzzurroAMTSHarvester/1.0 (+https://lidoazzurrocatania.com)"

ROUTE_TARGET = "D"
STOP_TO_LIDO = "1053"  # Kennedy Ovest (3) — 82 m from entrance
STOP_TO_CITY = "1131"  # Kennedy Est (18) — 35 m from entrance

ALERT_LOOKBACK_DAYS = 45
SUMMER_TRIP_THRESHOLD = 30  # weekday to_lido trips >= 30 => summer boost active

ALERT_PATTERN = re.compile(
    r"\b(?:linea\s+d|circolare\s+d|plaia|playa)\b", re.IGNORECASE
)
TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")

STOPS_META = {
    "to_lido": {
        "id": STOP_TO_LIDO,
        "name": "Kennedy Ovest (3)",
        "walk_m": 82,
        "moovle_it": "https://www.moovle.me/regioni/catania/fermate/kennedy-ovest-3/",
        "moovle_en": "https://www.moovle.me/regions/catania/stops/kennedy-ovest-3/",
    },
    "to_city": {
        "id": STOP_TO_CITY,
        "name": "Kennedy Est (18)",
        "walk_m": 35,
        "moovle_it": "https://www.moovle.me/regioni/catania/fermate/kennedy-est-18/",
        "moovle_en": "https://www.moovle.me/regions/catania/stops/kennedy-est-18/",
    },
}

SUMMER_PORT_NOTE = {
    "it": (
        "In estate (07:05–21:00) il ritorno verso Stazione Centrale passa dal Porto "
        "per evitare il traffico di Via Tempio."
    ),
    "en": (
        "In summer (07:05–21:00), return buses to Catania Centrale take the Port "
        "bypass to skip coastal traffic."
    ),
}

WEEKDAY_COLS = (
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
)


def default_output_path() -> Path:
    return Path(__file__).resolve().parent.parent / "data" / "amts-linea-d.json"


def normalize_hhmm(raw: str) -> str | None:
    """Normalize GTFS H:MM:SS or HH:MM:SS to zero-padded HH:MM."""
    text = (raw or "").strip()
    if not text:
        return None
    parts = text.split(":")
    if len(parts) < 2:
        return None
    try:
        hours = int(parts[0])
        minutes = int(parts[1])
    except ValueError:
        return None
    if hours < 0 or not (0 <= minutes < 60):
        return None
    return f"{hours:02d}:{minutes:02d}"


def hhmm_to_minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def strip_html(raw: str) -> str:
    text = TAG_RE.sub(" ", raw or "")
    text = html.unescape(text)
    return WS_RE.sub(" ", text).strip()


def load_json_if_exists(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def fetch_gtfs(
    url: str,
    etag: str | None,
    last_modified: str | None,
    force: bool,
    timeout: int,
) -> tuple[bytes | None, dict[str, str]]:
    """Fetch GTFS ZIP with conditional ETag / Last-Modified headers.

    Returns (zip_bytes, headers_meta). zip_bytes is None on HTTP 304 Not Modified.
    """
    headers = {"User-Agent": USER_AGENT}
    if not force:
        if etag:
            headers["If-None-Match"] = etag
        if last_modified:
            headers["If-Modified-Since"] = last_modified

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            meta = {
                "etag": resp.headers.get("ETag", "").strip(),
                "last_modified": resp.headers.get("Last-Modified", "").strip(),
            }
            return resp.read(), meta
    except urllib.error.HTTPError as exc:
        if exc.code == 304:
            return None, {
                "etag": etag or "",
                "last_modified": last_modified or "",
            }
        raise


def fetch_alerts(url: str, now_utc: dt.datetime, timeout: int) -> list[dict[str, str]]:
    """Fetch recent AMTS WordPress notices mentioning Linea D or Plaia.

    Gracefully returns [] on timeout, network error, or malformed response.
    """
    cutoff_date = (now_utc - dt.timedelta(days=ALERT_LOOKBACK_DAYS)).date()
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            posts = json.loads(resp.read().decode("utf-8"))
    except (OSError, urllib.error.URLError, json.JSONDecodeError, ValueError) as exc:
        print(f"[warn] AMTS WP alerts unreachable ({exc}); continuing with empty alerts.", file=sys.stderr)
        return []

    if not isinstance(posts, list):
        return []

    alerts: list[dict[str, str]] = []
    seen_urls: set[str] = set()
    for post in posts:
        if not isinstance(post, dict):
            continue
        raw_date = str(post.get("date") or "")[:10]
        try:
            post_date = dt.date.fromisoformat(raw_date)
        except ValueError:
            continue
        if post_date < cutoff_date:
            continue

        title = strip_html(str((post.get("title") or {}).get("rendered") or ""))
        excerpt = strip_html(str((post.get("excerpt") or {}).get("rendered") or ""))
        content = strip_html(str((post.get("content") or {}).get("rendered") or ""))
        haystack = f"{title} {excerpt} {content}"
        if not ALERT_PATTERN.search(haystack):
            continue

        link = str(post.get("link") or "").strip()
        if not title or not link or link in seen_urls:
            continue
        seen_urls.add(link)
        alerts.append({"date": post_date.isoformat(), "title": title, "url": link})

    alerts.sort(key=lambda a: a["date"], reverse=True)
    return alerts


def open_gtfs_csv(zf: zipfile.ZipFile, filename: str) -> csv.DictReader[str]:
    return csv.DictReader(io.TextIOWrapper(zf.open(filename), encoding="utf-8-sig"))


def parse_gtfs_date(yyyymmdd: str) -> dt.date | None:
    s = (yyyymmdd or "").strip()
    if len(s) != 8 or not s.isdigit():
        return None
    try:
        return dt.date(int(s[:4]), int(s[4:6]), int(s[6:8]))
    except ValueError:
        return None


def compute_cadence(
    season: str, weekday_to_lido: list[list[str]]
) -> dict[str, str]:
    """Compute human-friendly IT/EN cadence strings from actual weekday trips."""
    daytime_arrivals = [
        hhmm_to_minutes(pair[1])
        for pair in weekday_to_lido
        if 8 * 60 <= hhmm_to_minutes(pair[1]) < 20 * 60
    ]
    diffs = [
        daytime_arrivals[i + 1] - daytime_arrivals[i]
        for i in range(len(daytime_arrivals) - 1)
        if 0 < daytime_arrivals[i + 1] - daytime_arrivals[i] <= 120
    ]

    if season == "summer":
        if diffs:
            sorted_d = sorted(diffs)
            low = sorted_d[max(0, (len(sorted_d) - 1) // 4)]
            high = sorted_d[min(len(sorted_d) - 1, (3 * (len(sorted_d) - 1)) // 4)]
            hw_str = f"{low}–{high} min" if low != high else f"{low} min"
        else:
            hw_str = "15–20 min"
        first_origin = weekday_to_lido[0][0] if weekday_to_lido else "05:35"
        last_origin = weekday_to_lido[-1][0] if weekday_to_lido else "24:00"
        return {
            "it": f"Orario estivo · ogni {hw_str} ({first_origin}–{last_origin})",
            "en": f"Summer schedule · every {hw_str} ({first_origin}–{last_origin})",
        }

    med_hw = round(statistics.median(diffs)) if diffs else 60
    return {
        "it": f"Orario invernale · ogni {med_hw} min (in estate ogni 15–20 min)",
        "en": f"Winter schedule · every {med_hw} min (every 15–20 min in summer)",
    }


def extract_linea_d(zip_bytes: bytes) -> dict[str, Any]:
    """Parse AMTCT.zip and return normalized Route D calendar & schedules."""
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        names = set(zf.namelist())
        required = {"routes.txt", "trips.txt", "stop_times.txt"}
        missing = required - names
        if missing:
            raise ValueError(f"GTFS archive missing required files: {sorted(missing)}")

        # 1. Identify Route D route_id(s)
        route_ids: set[str] = set()
        for row in open_gtfs_csv(zf, "routes.txt"):
            rid = (row.get("route_id") or "").strip()
            short_name = (row.get("route_short_name") or "").strip()
            if rid == ROUTE_TARGET or short_name == ROUTE_TARGET:
                route_ids.add(rid)
        if not route_ids:
            raise ValueError("Route D not found in routes.txt")

        # 2. Collect Route D trips -> service_id
        trip_to_service: dict[str, str] = {}
        route_services: set[str] = set()
        for row in open_gtfs_csv(zf, "trips.txt"):
            if (row.get("route_id") or "").strip() in route_ids:
                tid = (row.get("trip_id") or "").strip()
                sid = (row.get("service_id") or "").strip()
                if tid and sid:
                    trip_to_service[tid] = sid
                    route_services.add(sid)
        if not trip_to_service:
            raise ValueError("No trips found for Route D in trips.txt")

        # 3. Extract stop_times only for Route D trips
        trip_stops: dict[str, list[tuple[int, str, str, str]]] = collections.defaultdict(list)
        for row in open_gtfs_csv(zf, "stop_times.txt"):
            tid = (row.get("trip_id") or "").strip()
            if tid not in trip_to_service:
                continue
            try:
                seq = int((row.get("stop_sequence") or "0").strip())
            except ValueError:
                continue
            stop_id = (row.get("stop_id") or "").strip()
            arr = (row.get("arrival_time") or "").strip()
            dep = (row.get("departure_time") or "").strip()
            trip_stops[tid].append((seq, stop_id, arr, dep))

        # 4. Build per-service to_lido and to_city pairs
        svc_to_lido: dict[str, set[tuple[str, str]]] = collections.defaultdict(set)
        svc_to_city: dict[str, set[tuple[str, str]]] = collections.defaultdict(set)

        for tid, stops in trip_stops.items():
            if not stops:
                continue
            stops.sort(key=lambda s: s[0])
            sid = trip_to_service[tid]
            first_dep = normalize_hhmm(stops[0][3] or stops[0][2])
            last_arr = normalize_hhmm(stops[-1][2] or stops[-1][3])

            for _, stop_id, arr, dep in stops:
                if stop_id == STOP_TO_LIDO:
                    at_lido = normalize_hhmm(arr or dep)
                    if first_dep and at_lido:
                        svc_to_lido[sid].add((first_dep, at_lido))
                elif stop_id == STOP_TO_CITY:
                    from_lido = normalize_hhmm(dep or arr)
                    if from_lido and last_arr:
                        svc_to_city[sid].add((from_lido, last_arr))

        # 5. Expand calendar.txt (if present) and calendar_dates.txt (if present)
        date_services: dict[dt.date, set[str]] = collections.defaultdict(set)

        if "calendar.txt" in names:
            for row in open_gtfs_csv(zf, "calendar.txt"):
                sid = (row.get("service_id") or "").strip()
                if sid not in route_services:
                    continue
                start_d = parse_gtfs_date(row.get("start_date") or "")
                end_d = parse_gtfs_date(row.get("end_date") or "")
                if not start_d or not end_d or end_d < start_d:
                    continue
                active_weekdays = {
                    idx
                    for idx, col in enumerate(WEEKDAY_COLS)
                    if (row.get(col) or "").strip() == "1"
                }
                cur = start_d
                while cur <= end_d:
                    if cur.weekday() in active_weekdays:
                        date_services[cur].add(sid)
                    cur += dt.timedelta(days=1)

        if "calendar_dates.txt" in names:
            for row in open_gtfs_csv(zf, "calendar_dates.txt"):
                sid = (row.get("service_id") or "").strip()
                if sid not in route_services:
                    continue
                d = parse_gtfs_date(row.get("date") or "")
                if not d:
                    continue
                exc = (row.get("exception_type") or "").strip()
                if exc == "1":
                    date_services[d].add(sid)
                elif exc == "2":
                    date_services[d].discard(sid)

    # 6. Deduplicate schedules across dates into canonical compact keys
    #    Map signature -> list of dates using that exact combined schedule
    sig_to_dates: dict[tuple[tuple[tuple[str, str], ...], tuple[tuple[str, str], ...]], list[dt.date]] = (
        collections.defaultdict(list)
    )

    for d in sorted(date_services):
        sids = date_services[d]
        if not sids:
            continue
        lido_set: set[tuple[str, str]] = set()
        city_set: set[tuple[str, str]] = set()
        for sid in sids:
            lido_set.update(svc_to_lido.get(sid, set()))
            city_set.update(svc_to_city.get(sid, set()))
        if not lido_set and not city_set:
            continue

        # Sort to_lido by arrival at Lido; to_city by departure from Lido
        lido_sorted = tuple(
            sorted(lido_set, key=lambda p: (hhmm_to_minutes(p[1]), hhmm_to_minutes(p[0])))
        )
        city_sorted = tuple(
            sorted(city_set, key=lambda p: (hhmm_to_minutes(p[0]), hhmm_to_minutes(p[1])))
        )
        sig_to_dates[(lido_sorted, city_sorted)].append(d)

    if not sig_to_dates:
        # Rare fallback if feed had trips but no calendar dates
        for sid in sorted(route_services):
            lido_sorted = tuple(
                sorted(svc_to_lido.get(sid, set()), key=lambda p: (hhmm_to_minutes(p[1]), hhmm_to_minutes(p[0])))
            )
            city_sorted = tuple(
                sorted(svc_to_city.get(sid, set()), key=lambda p: (hhmm_to_minutes(p[0]), hhmm_to_minutes(p[1])))
            )
            if lido_sorted or city_sorted:
                sig_to_dates[(lido_sorted, city_sorted)] = []

    # Order unique schedules by descending trip count, then descending date count
    ordered_sigs = sorted(
        sig_to_dates.items(),
        key=lambda item: (-len(item[0][0]), -len(item[1]), item[0][0]),
    )

    schedules: dict[str, dict[str, list[list[str]]]] = {}
    dates_map: dict[str, str] = {}
    weekday_counts: collections.Counter[str] = collections.Counter()
    sunday_counts: collections.Counter[str] = collections.Counter()

    for idx, ((lido_sorted, city_sorted), date_list) in enumerate(ordered_sigs, start=1):
        key = f"s{idx}"
        schedules[key] = {
            "to_lido": [[a, b] for a, b in lido_sorted],
            "to_city": [[a, b] for a, b in city_sorted],
        }
        for d in date_list:
            dates_map[d.isoformat()] = key
            if d.weekday() < 5:
                weekday_counts[key] += 1
            elif d.weekday() == 6:
                sunday_counts[key] += 1

    sorted_dates = dict(sorted(dates_map.items()))
    all_iso_dates = sorted(sorted_dates.keys())
    valid_from = all_iso_dates[0] if all_iso_dates else ""
    valid_to = all_iso_dates[-1] if all_iso_dates else ""

    # Determine weekday & holiday fallbacks
    all_keys = list(schedules.keys())
    if weekday_counts:
        fallback_weekday = max(
            weekday_counts.keys(),
            key=lambda k: (len(schedules[k]["to_lido"]), weekday_counts[k]),
        )
    else:
        fallback_weekday = max(all_keys, key=lambda k: len(schedules[k]["to_lido"]))

    if sunday_counts:
        fallback_holiday = max(
            sunday_counts.keys(),
            key=lambda k: (sunday_counts[k], len(schedules[k]["to_lido"])),
        )
    else:
        fallback_holiday = min(all_keys, key=lambda k: len(schedules[k]["to_lido"]))

    weekday_to_lido = schedules[fallback_weekday]["to_lido"]
    season = "summer" if len(weekday_to_lido) >= SUMMER_TRIP_THRESHOLD else "winter"
    cadence = compute_cadence(season, weekday_to_lido)

    return {
        "valid_from": valid_from,
        "valid_to": valid_to,
        "season": season,
        "cadence": cadence,
        "dates": sorted_dates,
        "fallback": {
            "weekday": fallback_weekday,
            "holiday": fallback_holiday,
        },
        "schedules": schedules,
    }


def write_compact_json(path: Path, payload: dict[str, Any]) -> int:
    """Write compact JSON (~2–5 KB) with atomic replace and return byte size."""
    path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(serialized, encoding="utf-8")
    tmp_path.replace(path)
    return len(serialized.encode("utf-8"))


def save_state(state_path: Path, etag: str, last_modified: str, updated_utc: str) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(
        json.dumps(
            {
                "etag": etag,
                "last_modified": last_modified,
                "updated_utc": updated_utc,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Sync AMTS Catania Linea D GTFS timetable & alerts to JSON."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=default_output_path(),
        help="Destination JSON path (default: data/amts-linea-d.json).",
    )
    parser.add_argument(
        "--state",
        type=Path,
        default=None,
        help="Optional cache state JSON path for ETag / Last-Modified tracking.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Bypass ETag / Last-Modified cache and force full re-download.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="HTTP timeout in seconds for GTFS download (default: 30).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    now_utc = dt.datetime.now(dt.timezone.utc)
    updated_utc = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")

    existing = load_json_if_exists(args.output)
    state = load_json_if_exists(args.state) if args.state else None

    cached_etag = (state or existing or {}).get("etag") or None
    cached_last_mod = (state or existing or {}).get("last_modified") or None

    zip_bytes, http_meta = fetch_gtfs(
        url=GTFS_URL,
        etag=cached_etag,
        last_modified=cached_last_mod,
        force=args.force,
        timeout=args.timeout,
    )

    alerts = fetch_alerts(WP_ALERTS_URL, now_utc=now_utc, timeout=min(args.timeout, 12))

    if zip_bytes is None and existing is not None:
        if existing.get("alerts") == alerts:
            print(
                f"[amts] GTFS unchanged (304 Not Modified, etag={cached_etag}) "
                f"and alerts unchanged ({len(alerts)}); skipping write."
            )
            return 0
        existing["alerts"] = alerts
        existing["updated_utc"] = updated_utc
        size = write_compact_json(args.output, existing)
        if args.state:
            save_state(args.state, existing.get("etag", ""), existing.get("last_modified", ""), updated_utc)
        print(
            f"[amts] GTFS unchanged (304), updated alerts ({len(alerts)}) -> "
            f"{args.output} ({size} bytes)"
        )
        return 0

    if zip_bytes is None:
        # Output missing despite 304; force a full download
        zip_bytes, http_meta = fetch_gtfs(
            url=GTFS_URL, etag=None, last_modified=None, force=True, timeout=args.timeout
        )
        if zip_bytes is None:
            raise RuntimeError("Unexpected 304 response on forced GTFS download")

    parsed = extract_linea_d(zip_bytes)

    payload: dict[str, Any] = {
        "source": "AMTS Catania GTFS (IODL v2.0)",
        "gtfs_url": GTFS_URL,
        "etag": http_meta["etag"],
        "last_modified": http_meta["last_modified"],
        "updated_utc": updated_utc,
        "valid_from": parsed["valid_from"],
        "valid_to": parsed["valid_to"],
        "route": ROUTE_TARGET,
        "season": parsed["season"],
        "cadence": parsed["cadence"],
        "summer_port_note": SUMMER_PORT_NOTE,
        "stops": STOPS_META,
        "dates": parsed["dates"],
        "fallback": parsed["fallback"],
        "schedules": parsed["schedules"],
        "alerts": alerts,
    }

    size = write_compact_json(args.output, payload)
    if args.state:
        save_state(args.state, payload["etag"], payload["last_modified"], updated_utc)

    sched_summary = ", ".join(
        f"{k}:{len(v['to_lido'])}/{len(v['to_city'])}"
        for k, v in payload["schedules"].items()
    )
    print(
        f"[amts] Synced Route D ({payload['season']}, {payload['valid_from']}..{payload['valid_to']}) "
        f"-> {args.output} ({size} bytes) | schedules(to_lido/to_city): {sched_summary} "
        f"| fallback={payload['fallback']} | alerts={len(alerts)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
