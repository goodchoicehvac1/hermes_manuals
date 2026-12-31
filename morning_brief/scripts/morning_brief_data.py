"""아침 브리핑 자료 수집 스크립트 (Hermes 예약 작업용).

Hermes 예약 작업이 실행될 때마다 먼저 이 스크립트를 돌리고,
출력 내용을 AI에게 넘겨 브리핑을 쓰게 합니다.
읽기만 합니다. 메일 발송·일정 변경은 하지 않습니다.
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
GAPI = HERMES_HOME / "skills" / "productivity" / "google-workspace" / "scripts" / "google_api.py"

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


def gapi(*args):
    if not GAPI.exists():
        return None, "google-workspace 스킬이 없음"
    try:
        p = subprocess.run(
            [sys.executable, str(GAPI), *args],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=45,
            env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"},
        )
    except Exception as e:
        return None, str(e)
    if p.returncode != 0:
        msg = (p.stderr or p.stdout).strip().splitlines()
        return None, msg[-1] if msg else f"exit {p.returncode}"
    try:
        return json.loads(p.stdout), None
    except ValueError:
        return None, "응답 해석 실패"


def calendar(now):
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=1)
    data, err = gapi("calendar", "list", "--start", start.isoformat(), "--end", end.isoformat(), "--max", "30")
    if err:
        return f"캘린더 미연결 또는 오류: {err}"
    if not data:
        return "오늘 일정 없음"
    out = []
    for ev in data:
        s, e = ev.get("start", ""), ev.get("end", "")
        when = "종일" if len(str(s)) <= 10 else f"{str(s)[11:16]}~{str(e)[11:16]}"
        loc = f" @ {ev['location']}" if ev.get("location") else ""
        out.append(f"- {when} {ev.get('summary', '(제목 없음)')}{loc}")
    return "\n".join(out)


def gmail():
    query = "is:unread newer_than:1d -category:promotions -category:social"
    data, err = gapi("gmail", "search", query, "--max", "20")
    if err:
        return f"Gmail 미연결 또는 오류: {err}"
    if not data:
        return "최근 24시간 안 읽은 메일 없음"
    out = []
    for m in data:
        snippet = (m.get("snippet") or "").replace("\n", " ")[:160]
        out.append(f"- 보낸이: {m.get('from', '')} | 제목: {m.get('subject', '')} | 미리보기: {snippet}")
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
