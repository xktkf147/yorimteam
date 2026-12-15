---
name: ics-alarm
description: 식단표의 조리 시작 시각에 맞춰 캘린더 알람 파일(.ics)을 만든다. 매일 반복 옵션 지원. 알람 만들기, 캘린더 파일, ics, 조리 시간 알림 요청에 사용한다.
---

# 조리 알람(.ics) 만들기

## 왜 스크립트를 쓰는가
.ics는 줄 끝 문자(CRLF), 특수문자 이스케이프, UID 규칙이 까다롭다. 손으로 쓰면 캘린더 앱이 파일을 거부하는 경우가 생긴다. 그래서 `scripts/make_ics.py`가 만든다.

## 절차
1. `output/식단표.md`에서 날짜, 조리 시작 시각, 메뉴, 조리 시간을 읽어 JSON으로 만든다. 위치는 `_workspace/05_alarm_input.json`.

```json
{
  "timezone": "Asia/Seoul",
  "alarm_minutes_before": 10,
  "repeat_daily": false,
  "events": [
    {"date": "2026-12-25", "start": "18:00", "minutes": 90, "title": "크리스마스 홈파티 요리 시작", "description": "메뉴: ..."}
  ]
}
```

2. 실행:
`python .claude/skills/ics-alarm/scripts/make_ics.py _workspace/05_alarm_input.json output/알람.ics`
3. 스크립트가 알람 개수를 출력한다. 식단표의 날짜 수와 맞는지 확인한다.

## 반복 규칙
- `repeat_daily: true`이면 첫 이벤트에 매일 반복 규칙(`RRULE:FREQ=DAILY`)을 넣고 `repeat_until`(YYYY-MM-DD)까지 반복한다. 반복 종료일이 없으면 식단 마지막 날짜로 한다. 끝없이 반복되는 알람은 만들지 않는다.
- 반복을 켜면 메뉴가 날마다 다르므로, 제목은 "저녁 요리 시작"처럼 일반적으로 쓰고 메뉴는 식단표를 보라고 쓴다.

## 하지 않는 일
조리 시작 시각을 식단표에서 찾지 못하면 지어내지 말고 보고한다.
