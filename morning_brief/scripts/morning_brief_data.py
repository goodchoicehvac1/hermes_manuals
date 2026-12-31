"""아침 브리핑 자료 수집 스크립트 (Hermes 예약 작업용).

Hermes 예약 작업이 실행될 때마다 먼저 이 스크립트를 돌리고,
출력 내용을 AI에게 넘겨 브리핑을 쓰게 합니다.
Gmail·캘린더는 Hermes 커넥터의 읽기 전용 호출(hermes connectors call)로만 가져옵니다.
메일 발송·일정 변경은 하지 않습니다.
"""
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

KST = timezone(timedelta(hours=9))
LAT, LON = 37.5634, 127.0369  # 서울 성동구
HERMES_HOME = Path(os.environ.get("HERMES_HOME") or Path(__file__).resolve().parents[1])
HERMES_EXE = HERMES_HOME / "bin" / ("hermes.exe" if os.name == "nt" else "hermes")

WEATHER_KO = {
    0: "맑음", 1: "대체로 맑음", 2: "구름 조금", 3: "흐림", 45: "안개", 48: "서리 안개",
    51: "약한 이슬비", 53: "이슬비", 55: "강한 이슬비", 56: "어는 이슬비", 57: "강한 어는 이슬비",
    61: "약한 비", 63: "비", 65: "강한 비", 66: "어는 비", 67: "강한 어는 비",
    71: "약한 눈", 73: "눈", 75: "강한 눈", 77: "싸락눈", 80: "약한 소나기", 81: "소나기",
    82: "강한 소나기", 85: "약한 눈소나기", 86: "강한 눈소나기", 95: "뇌우",
    96: "우박 동반 뇌우", 99: "강한 우박 동반 뇌우",
}


def weather():
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={LAT}&longitude={LON}"
        "&current=temperature_2m,apparent_temperature,weather_code,wind_speed_10m"
        "&hourly=temperature_2m,apparent_temperature,precipitation_probability,weather_code"
        "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max,"
        "precipitation_sum,weather_code,wind_speed_10m_max,uv_index_max"
        "&timezone=Asia%2FSeoul&forecast_days=1&wind_speed_unit=ms"
    )
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            d = json.load(r)
    except Exception as e:  # 네트워크 오류 등
        return f"날씨 조회 실패: {e}"
    c, dl, h = d["current"], d["daily"], d["hourly"]
    lines = [
        f"현재 {c['temperature_2m']}°C (체감 {c['apparent_temperature']}°C), "
        f"{WEATHER_KO.get(c['weather_code'], c['weather_code'])}, 바람 {c['wind_speed_10m']} m/s",
        f"오늘 최저 {dl['temperature_2m_min'][0]}°C / 최고 {dl['temperature_2m_max'][0]}°C, "
        f"{WEATHER_KO.get(dl['weather_code'][0], dl['weather_code'][0])}, "
        f"강수확률 최대 {dl['precipitation_probability_max'][0]}%, 강수량 {dl['precipitation_sum'][0]} mm, "
        f"최대 풍속 {dl['wind_speed_10m_max'][0]} m/s, 자외선 지수 최대 {dl['uv_index_max'][0]}",
        "시간대별:",
    ]
    for i, t in enumerate(h["time"]):
        hour = int(t[11:13])
        if hour in (7, 9, 12, 15, 18, 21):
            lines.append(
                f"  {hour:02d}시 {h['temperature_2m'][i]}°C (체감 {h['apparent_temperature'][i]}°C), "
                f"{WEATHER_KO.get(h['weather_code'][i], h['weather_code'][i])}, "
                f"강수확률 {h['precipitation_probability'][i]}%"
            )
    return "\n".join(lines)


def connector_call(app, tool, args):
    """Hermes 커넥터(읽기 전용 호출)로 데이터를 가져옴. 실패 시 (None, 오류) 반환."""
    exe = str(HERMES_EXE) if HERMES_EXE.exists() else "hermes"
    try:
        p = subprocess.run(
            [exe, "connectors", "call", app, tool, "--args", json.dumps(args, ensure_ascii=False)],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60,
            env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"},
        )
    except Exception as e:
        return None, str(e)
    if p.returncode == 3:
        return None, "로그인 필요 (hermes connectors connect " + app + ")"
    if p.returncode != 0:
        msg = (p.stderr or p.stdout).strip().splitlines()
        return None, msg[-1][:200] if msg else f"exit {p.returncode}"
    try:
        return json.loads(p.stdout), None
    except ValueError:
        return None, "응답 해석 실패"


def find_records(obj, keys):
    """응답 JSON 안에서 keys 중 하나를 가진 dict 목록을 찾아 반환."""
    if isinstance(obj, list):
        if obj and all(isinstance(x, dict) for x in obj) and any(k in obj[0] for k in keys):
            return obj
        for x in obj:
            r = find_records(x, keys)
            if r:
                return r
    elif isinstance(obj, dict):
        for v in obj.values():
            r = find_records(v, keys)
            if r:
                return r
    return []


def pick(d, *names):
    for n in names:
        v = d.get(n)
        if isinstance(v, dict):
            v = v.get("dateTime") or v.get("date")
        if v:
            return str(v)
    return ""


def calendar(now):
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=1)
    data, err = connector_call("googlecalendar", "GOOGLECALENDAR_EVENTS_LIST", {
        "calendarId": "primary", "timeMin": start.isoformat(), "timeMax": end.isoformat(),
        "singleEvents": True, "orderBy": "startTime", "maxResults": 30,
    })
    if err:
        return f"캘린더 미연결 또는 오류: {err}"
    events = find_records(data, ("summary", "start"))
    if not events:
        return "오늘 일정 없음"
    out = []
    for ev in events:
        s, e = pick(ev, "start"), pick(ev, "end")
        when = "종일" if len(s) <= 10 else f"{s[11:16]}~{e[11:16]}"
        loc = f" @ {ev['location']}" if ev.get("location") else ""
        out.append(f"- {when} {ev.get('summary', '(제목 없음)')}{loc}")
    return "\n".join(out)


def gmail():
    query = "is:unread newer_than:1d -category:promotions -category:social"
    data, err = connector_call("gmail", "GMAIL_FETCH_EMAILS", {
        "query": query, "max_results": 20, "include_payload": False, "verbose": False,
    })
    if err:
        return f"Gmail 미연결 또는 오류: {err}"
    msgs = find_records(data, ("subject", "sender", "messageId", "from"))
    if not msgs:
        return "최근 24시간 안 읽은 메일 없음"
    out = []
    for m in msgs:
        prev = m.get("preview")
        snippet = (prev.get("body") if isinstance(prev, dict) else None) or m.get("snippet") or m.get("messageText") or ""
        snippet = " ".join(str(snippet).split())[:160]  # 미리보기 160자까지만 (SOUL 5번 원칙 예외 범위)
        out.append(f"- 보낸이: {pick(m, 'sender', 'from')} | 제목: {pick(m, 'subject')} | 미리보기: {snippet}")
    return "\n".join(out)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # Hermes는 Windows에서 UTF-8로 읽음
    except Exception:
        pass
    now = datetime.now(KST)
    days = "월화수목금토일"
    print(f"[기준 시각] {now:%Y-%m-%d} ({days[now.weekday()]}) {now:%H:%M} KST, 서울 성동구")
    print("\n[날씨]\n" + weather())
    print("\n[오늘 일정]\n" + calendar(now))
    print("\n[안 읽은 메일 (최근 24시간, 광고·SNS 제외)]\n" + gmail())


if __name__ == "__main__":
    main()
