#!/usr/bin/env python3
"""식단 알람 JSON을 .ics(RFC 5545)로 변환한다. 사용: make_ics.py 입력.json 출력.ics"""
import json
import sys
import uuid
from datetime import datetime, timedelta, timezone


def esc(text):
    return (str(text).replace("\\", "\\\\").replace(";", "\\;")
            .replace(",", "\\,").replace("\n", "\\n"))


def fold(line):
    # RFC 5545: 75옥텟 초과 시 접는다. 한글(3바이트)이 잘리지 않게 문자 단위로 센다.
    out, cur, size = [], "", 0
    for ch in line:
        b = len(ch.encode("utf-8"))
        if size + b > 74:
            out.append(cur)
            cur, size = " " + ch, 1 + b
        else:
            cur += ch
            size += b
    out.append(cur)
    return "\r\n".join(out)


def main():
    if len(sys.argv) != 3:
        sys.exit("사용법: make_ics.py 입력.json 출력.ics")
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    tz = data.get("timezone", "Asia/Seoul")
    before = int(data.get("alarm_minutes_before", 10))
    repeat = bool(data.get("repeat_daily", False))
    until = data.get("repeat_until")
    events = data["events"]
    if not events:
        sys.exit("이벤트가 없다")
    if repeat:
        events = events[:1]
        if not until:
            sys.exit("repeat_daily에는 repeat_until이 필요하다")

    now = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//cooking-curation//KO",
             "CALSCALE:GREGORIAN", "METHOD:PUBLISH"]
    for ev in events:
        start = datetime.strptime(f'{ev["date"]} {ev["start"]}', "%Y-%m-%d %H:%M")
        end = start + timedelta(minutes=int(ev["minutes"]))
        lines += ["BEGIN:VEVENT", f"UID:{uuid.uuid4()}@cooking-curation",
                  f"DTSTAMP:{now}",
                  f"DTSTART;TZID={tz}:{start:%Y%m%dT%H%M%S}",
                  f"DTEND;TZID={tz}:{end:%Y%m%dT%H%M%S}",
                  f"SUMMARY:{esc(ev['title'])}"]
        if ev.get("description"):
            lines.append(f"DESCRIPTION:{esc(ev['description'])}")
        if repeat:
            u = datetime.strptime(until, "%Y-%m-%d")
            lines.append(f"RRULE:FREQ=DAILY;UNTIL={u:%Y%m%d}T235959")
        lines += ["BEGIN:VALARM", "ACTION:DISPLAY",
                  f"DESCRIPTION:{esc(ev['title'])}",
                  f"TRIGGER:-PT{before}M", "END:VALARM", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    with open(sys.argv[2], "w", encoding="utf-8", newline="") as f:
        f.write("\r\n".join(fold(l) for l in lines) + "\r\n")
    print(f"알람 {len(events)}개 생성: {sys.argv[2]}")


if __name__ == "__main__":
    main()
