#!/usr/bin/env python3
"""Build the 4-language teardown site for https://youtu.be/JeUdBY3GJNM.
Paper editorial sheet (yt-video-teardown-site v1.5 default)."""
import html
import pathlib
import re

BASE = pathlib.Path(__file__).resolve().parent.parent
DATE = "2026.12.17"
SLUG = "gpt63-astra-vibe-1217"
VIDEO_ID = "JeUdBY3GJNM"

# ---------- rea-video facts (out/breakdown.json; filled after decompose) ----------
SHOTS = 44
VERDICT_KO = "스크린 녹화 중심 + 짧은 타이틀 모션·오버레이 (rea-video 자동 분류)"
CONF = "0.674"
PROD_ROWS = [
    ("42", "화면 녹화 / UI", "ChatGPT 웹, filebox(Chrome), Codex 데스크탑, CokacRecorder 설정 — 발화 설명과 함께 화면 조작을 녹화"),
    ("1", "손글씨 실사 클립", "도입부: 손가락으로 나무 위에 글씨 쓰기 (인물 없음, 손만 등장)"),
    ("1", "타이틀 모션 그래픽", "‘녹화. 정지. 붙V’ 3D 타이틀 카드 (4:04 부근)"),
]
SHOT_NOTE = "44개 샷, 545.7초, 평균 12.4초, 신뢰도 0.674. 자막 256줄(등장 효과: hard in 88 · scale pop 36 · type-on 5 · fade in 3 · slide in 1), 스티커 5개, 컷 11 · 디졸브 16 · 점프 13 · 와이프 3. VLM 없이 픽셀 통계로만 분류해 신뢰도가 제한적이며, UI 화면 녹화를 code_render로 묶어 세므로 97%를 ‘코드로 그린 화면’으로만 읽으면 안 됩니다. 도입부 손글씨 클립은 인물 얼굴 없이 손만 등장합니다."


def esc(s):
    return html.escape(str(s), quote=True)


def page_head(lang, theme_light, theme_dark):
    inline = (
        "(function(){try{var r=document.documentElement;var s=localStorage.getItem('theme');"
        "if(s==='light'||s==='dark'){r.dataset.theme=s;return;}"
        "var d=r.getAttribute('data-theme-default')==='dark';"
        "var o=!!(window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches);"
        "r.dataset.theme=d?'dark':(o?'dark':'light');}catch(e){}})();"
    )
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{TITLE}}</title>
<meta name="description" content="{{DESC}}">
<meta name="theme-color" content="{theme_light}" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="{theme_dark}" media="(prefers-color-scheme: dark)">
<script>{inline}</script>
<link rel="stylesheet" href="__CSS__">
<link rel="alternate" hreflang="ko" href="https://dogebi.github.io/{SLUG}/">
<link rel="alternate" hreflang="en" href="https://dogebi.github.io/{SLUG}/en/">
<link rel="alternate" hreflang="zh" href="https://dogebi.github.io/{SLUG}/zh/">
<link rel="alternate" hreflang="ja" href="https://dogebi.github.io/{SLUG}/ja/">
<link rel="alternate" hreflang="x-default" href="https://dogebi.github.io/{SLUG}/">
</head>
<body>
'''


def workflow_svg(nodes, aria):
    parts = [f'<svg viewBox="0 0 1010 168" role="img" aria-label="{esc(aria)}" xmlns="http://www.w3.org/2000/svg">']
    parts.append('<rect x="0" y="0" width="1010" height="168" fill="none"/>')
    for i, lines in enumerate(nodes):
        x = 6 + i * 201
        parts.append(f'<rect x="{x}" y="36" width="182" height="92" rx="4" fill="var(--card)" stroke="var(--rule)" stroke-width="1.5"/>')
        parts.append(f'<circle cx="{x+25}" cy="60" r="12" fill="var(--accent)"/>')
        parts.append(f'<text x="{x+25}" y="64.5" text-anchor="middle" font-family="ui-monospace,Consolas,monospace" font-size="12" font-weight="700" fill="var(--paper)">{i+1}</text>')
        parts.append(f'<text x="{x+91}" y="88" text-anchor="middle" font-family="system-ui,\'Malgun Gothic\',sans-serif" font-size="15" font-weight="600" fill="var(--ink)">{esc(lines[0])}</text>')
        parts.append(f'<text x="{x+91}" y="110" text-anchor="middle" font-family="system-ui,\'Malgun Gothic\',sans-serif" font-size="15" fill="var(--ink-2)">{esc(lines[1])}</text>')
        if i < 4:
            ax = x + 184
            parts.append(f'<path d="M{ax} 82 H{ax+10}" stroke="var(--accent)" stroke-width="1.8"/>')
            parts.append(f'<path d="M{ax+14} 82 l-6 -4 v8 z" fill="var(--accent)"/>')
    parts.append('</svg>')
    return ''.join(parts)


def readtime_svg(rows, aria):
    # rows: [(label, value_text, seconds)]
    mx = max(r[2] for r in rows)
    parts = [f'<svg viewBox="0 0 920 176" role="img" aria-label="{esc(aria)}" xmlns="http://www.w3.org/2000/svg">']
    for i, (label, val, sec) in enumerate(rows):
        y = 36 + i * 52
        w = round(420 * sec / mx, 1)
        parts.append(f'<text x="0" y="{y+14}" font-family="system-ui,\'Malgun Gothic\',sans-serif" font-size="14" fill="var(--ink-2)">{esc(label)}</text>')
        parts.append(f'<rect x="290" y="{y+2}" width="420" height="10" fill="var(--track)"/>')
        parts.append(f'<rect x="290" y="{y+2}" width="{w}" height="10" fill="var(--accent)"/>')
        parts.append(f'<text x="918" y="{y+14}" text-anchor="end" font-family="ui-monospace,Consolas,monospace" font-size="13" fill="var(--ink)">{esc(val)}</text>')
    parts.append('</svg>')
    return ''.join(parts)


def figure(src, alt, cap):
    return f'<figure><img src="{src}" alt="{esc(alt)}" width="1920" height="900" loading="eager"><figcaption>{cap}</figcaption></figure>'


def table(headers, rows):
    h = ''.join(f'<th scope="col">{x}</th>' for x in headers)
    body = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div class="tablewrap"><table><thead><tr>{h}</tr></thead><tbody>{body}</tbody></table></div>'


def ul(items):
    return '<ul class="clean">' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'


def tl(rows):
    out = ['<div class="timeline">']
    for t, title, desc in rows:
        out.append(f'<div class="tl-row"><span class="tl-time">{t}</span><span class="tl-title">{title}</span><span class="tl-desc">{desc}</span></div>')
    out.append('</div>')
    return ''.join(out)


# =============================== CONTENT ====================================
CONFIG = {
    "ko": {
        "lang": "ko", "name": "한국어", "home": "../", "prefix": "../",
        "title": "GPT 6.3 아스트라로 바이브코딩 버그 잡기 — 영상 해부",
        "desc": "GPT 6.3 아스트라의 비디오 언더스탠딩과 CokacRecorder로 바이브코딩 버그를 영상으로 설명하고 Codex에서 고치는 워크플로우 해부.",
        "topbar": "영상 해부 노트 / 2026.12.17",
        "kicker": "비디오 언더스탠딩 · 바이브코딩 · CokacRecorder",
        "h1": "영상 한 편으로<br>바이브코딩 버그를<br><em>잡는 워크플로우</em>",
        "lede": "GPT 6.3 아스트라는 화면과 소리를 함께 읽는 ‘비디오 언더스탠딩’을 내세웁니다. 이 영상은 손글씨 판독 데모로 그 능력을 보여 준 뒤, 화면 녹화로 버그 증상(잔상 남는 파일 이동)을 담아 Codex에 붙여넣고 타임스탬프 진단을 받아 고치는 실제 워크플로우를 보여 줍니다.",
        "meta": [
            ("원본", "비디오언더스탠딩 | 코드깎는 노인<br>「GPT 6.3 아스트라로 바이브코딩 버그를 단숨에 잡는 혁신적인 워크플로우」"),
            ("공개", "2026.12.17 · 조회 66 · 좋아요 5 (조회 시점)"),
            ("등장 도구", "ChatGPT 웹 · Codex 데스크탑 · CokacRecorder (macOS)"),
            ("영상", "9:06 (546초) · 1920×1080 60fps"),
        ],
        "toc": ["한 줄 결론", "언더스탠딩 데모", "영상이 필요한 이유", "잔상 버그 실연", "녹화→붙여넣기", "설정 투어", "영상 해부", "출처·면책"],
        "kpis": [("9:06", "영상 길이 (546초)"), ("3m 11s → 1m 37s", "필기 판독 1차·2차 처리 시간"), ("40s", "Codex 영상 진단 표시 시간"), ("1080p · 15fps", "제작자가 쓰는 녹화 설정")],
        "s1_title": "한 줄 결론",
        "s1_p": [
            "이 영상의 주장은 두 겹입니다. 첫째, GPT 6.3 아스트라의 <b>비디오 언더스탠딩</b>은 프레임마다 손끝 이동을 추적하고 화면과 소리를 함께 읽어 영상 속 의도를 추론합니다. 둘째, 그 능력을 <b>바이브코딩 디버깅</b>에 연결하면 “눌렀더니 나타났다 사라진다” 같은 시간적 버그를 말이나 스크린샷 대신 <b>녹화 영상 한 편</b>으로 설명할 수 있습니다.",
            "제작자는 파일 관리 앱 <code>filebox</code>의 잔상 버그를 <b>CokacRecorder</b>로 녹음·녹화해 Codex에 붙여넣고, Codex가 40초 만에 00:00–00:32 구간별로 원인을 정리한 뒤 수정까지 마무리되는 모습을 보여 줍니다.",
        ],
        "wf_cap": "영상이 제시하는 루프 — 녹화·복사·붙여넣기·진단·수정 (제작 워크플로우를 도식화한 것)",
        "wf_aria": "CokacRecorder로 증상 녹화, 클립보드 자동 복사, Codex에 붙여넣기, 타임스탬프 진단, 수정·검증의 5단계",
        "wf_nodes": [["증상", "녹화"], ["클립보드", "자동 복사"], ["Codex에", "붙여넣기"], ["타임스탬프", "진단"], ["수정 ·", "검증"]],
        "s2_title": "비디오 언더스탠딩 데모: 같은 문구, 두 번의 판독",
        "s2_p": [
            "도입부(0:00–1:24)에서 제작자는 손가락으로 나무 표면에 글씨를 쓰는 모습을 찍어 ChatGPT에 첨부하고 “확인해”라고만 보냅니다. 모델은 오른손 검지가 나무 위를 움직이고 두드리거나 긁히는 소리가 난다고 관찰한 뒤, “글씨를 쓰는 것 같다”고 답합니다. 이어 무슨 글자인지 묻자 <b>원본 영상에서 검지 끝 위치를 프레임마다 추적</b>해 이동 궤적을 분석합니다.",
            "1차 판독은 <b>“구두 닦는 노인”</b>(3m 11s)이었고, 모델 스스로 “뒤쪽 ‘는 노인’은 비교적 뚜렷하지만 앞부분은 획이 겹쳐 정확한 판독에 확신이 없다”고 밝혔습니다. 같은 문구를 한 글자씩 천천히 다시 써서 2차 영상(IMG_0157.MOV)을 주자, <b>“코드 깎는 노인”</b>(1m 37s)으로 읽고 궤적을 <b>코 → 드 → 깎 → 는 → 노 → 인</b>으로 제시하며 “앞선 영상도 같은 문구라면 처음에 잘못 판독했다”고 정정합니다.",
        ],
        "read_title": "화면에 표시된 처리 시간 (3m 11s / 1m 37s / Worked for 40s)",
        "read_aria": "처리 시간 비교 막대: ChatGPT 1차 3분 11초, 2차 1분 37초, Codex 영상 진단 40초",
        "read_rows": [("ChatGPT 1차 판독", "3m 11s", 191), ("ChatGPT 2차 판독", "1m 37s", 97), ("Codex 영상 진단", "40s", 40)],
        "read_cap": "화면에 표시된 처리 시간을 초 단위로 비교한 것. 네트워크·모델·대기 조건에 따라 달라질 수 있는 값입니다.",
        "demo_table": table(
            ["구분", "1차 영상", "2차 영상"],
            [["질문", "영상 첨부 + “확인해”", "IMG_0157.MOV + “이건 어떤지 확인해봐.”"],
             ["판독", "“구두 닦는 노인”으로 추정 — 뒤쪽 ‘는 노인’은 비교적 뚜렷, 앞부분 획 겹침으로 확신 없음", "“코드 깎는 노인” — 손끝 궤적 코 → 드 → 깎 → 는 → 노 → 인"],
             ["화면 표시 시간", "3m 11s 동안 처리함", "1m 37s 동안 처리함"],
             ["모델 표기", "GPT-6.3 Astra Medium", "GPT-6.3 Astra Medium"]]
        ),
        "demo_cap": "<b>1:24</b> ChatGPT 웹 화면. 두 번째 영상에서 ‘코드 깎는 노인’으로 정정한 응답. 화면 하단 자막 밴드는 잘라냈습니다.",
        "demo_note": "제작자는 이 기능이 “ChatGPT 웹, Codex 데스크탑 버전, API에서 사용 가능한 것으로 보인다”고 말합니다(영상 1:41–1:46). 이 페이지에서 별도로 확인한 사실이 아닙니다.",
        "s3_title": "영상이 필요한 이유: 스크린샷은 정적이다",
        "s3_p": [
            "바이브코딩에서 화면 결과물을 AI에게 보여 줄 때 보통 스크린샷을 캡처해 붙여넣습니다. 하지만 스크린샷은 한 순간만 담습니다. “무엇을 눌렀더니 요소가 잠깐 등장했다가 사라졌다” 같은 <b>시간에 걸친 상태 변화</b>는 설명하기 어렵습니다.",
            "제작자는 이럴 때 증상을 영상으로 녹화해 주면 말로 설명하는 대신 상황 자체를 전달할 수 있다고 말합니다. 아래 <code>filebox</code> 사례가 그 예입니다.",
        ],
        "s3_rows": [
            ("스크린샷", "결과 상태 하나만 담는다. 시간 흐름, 소리, 커서·키 입력의 순서는 남지 않는다."),
            ("화면 녹화 영상", "등장→사라짐 같은 전이, 클릭·드래그·스크롤, 키 입력, 시스템 소리와 나레이션을 한 번에 담는다."),
            ("AI가 얻는 것", "프레임별 궤적과 타임스탬프 — Codex는 “00:12–00:16에 포커스 변경”처럼 구간별로 원인을 짚는다."),
        ],
        "s4_title": "잔상 버그 실연: filebox의 잘라내기·붙여넣기",
        "s4_p": [
            "제작자가 만들고 있는 파일 관리 앱 <code>filebox</code>는 두 패널 사이에서 잘라내기·붙여넣기로 파일을 옮깁니다. 정상적으로는 하얀 글씨의 <code>file.mp4</code>(2.1 GB)가 반대쪽 패널로 이동합니다.",
            "버그는 이렇습니다. 잘라내기 → 붙여넣기 직후, 파일 이동이 완료되기 전에 포커스를 다른 곳으로 옮기면 <b>원본 패널에 흐린 잔상</b>이 남습니다. 이동은 끝났는데도 흐린 <code>file.mp4</code>가 남아 있고, 새로고침을 눌러야 사라집니다.",
        ],
        "s4_steps": [
            "왼쪽 패널의 <code>file.mp4</code>를 잘라내기",
            "오른쪽 패널에 붙여넣기",
            "이동이 끝나기 전에 포커스를 다른 곳으로 이동",
            "원본 패널에 흐린 <code>file.mp4</code> 잔상이 남음 → 새로고침해야 사라짐",
        ],
        "s4_mid": "제작자는 이 과정을 <b>CokacRecorder</b>로 녹화하면서 마이크로 상황을 말로 설명합니다. 녹화를 마치자 파일이 자동으로 클립보드에 복사되고, Codex 창에 그대로 붙여넣은 뒤 모델을 <b>GPT 6.3 Astra</b>로 두고 “확인해”라고 요청합니다.",
        "codex_quote": "파일 이동 중 포커스를 변경하면 원본 패널에 파일 잔상이 남는 버그입니다. … 이동 완료 후에도 원본 패널에 file.mp4 가 흐리게 남아 있음 … 새로고침하면 잔상이 사라짐",
        "codex_quote_by": "Codex 응답 중 인용(번역) · 5:46 화면 · 40초 처리 후",
        "s4_res": table(["구간", "Codex가 영상에서 읽어낸 내용"],
            [["00:00–00:08", "정상적으로 파일 이동 완료"],
             ["00:12–00:16", "붙여넣기 직후 이동이 완료되기 전에 포커스 변경"],
             ["00:16–00:30", "이동 완료 후에도 원본 패널에 file.mp4가 흐리게 남아 있음"],
             ["00:32", "새로고침하면 잔상이 사라짐"]]),
        "s4_end": "Codex는 “정확한 원인은 코드 확인이 필요하다”며 코드 수정을 이어 갔고, 제작자가 고쳐 달라고 요청한 뒤 결과가 정상 동작하는 것을 확인하는 장면으로 마무리됩니다(5:47–5:54).",
        "filebox_cap": "<b>2:40</b> filebox — 왼쪽 ‘내 파일 > data > fol’에 흐린 file.mp4(2.1 GB) 잔상, 오른쪽 ‘내 파일 > data2’에 이동된 file.mp4. 영상 자체 콜아웃과 자막은 하단을 잘라냈습니다.",
        "codex_cap": "<b>5:46</b> Codex 데스크탑 — CokacRecorder 녹화 파일을 GPT-6.3 Astra Medium이 40초 만에 구간별로 진단.",
        "s5_title": "녹화에서 붙여넣기까지: macOS 기본 vs 코각 레코더",
        "s5_p": [
            "macOS 기본 화면 기록은 ⌘⇧5로 도구 막대를 띄우고 → 녹화 버튼을 누르고 → 메뉴 막대의 정지 버튼으로 끝낸 뒤 → 바탕 화면에 생긴 파일을 우클릭해 ‘복사’를 누르고 → AI 채팅창에 붙여넣어야 합니다.",
            "제작자가 소개하는 <b>코각 레코더(CokacRecorder)</b>는 단축키 <b>⌃⌥⌘R</b> 한 번으로 시작하고 같은 키로 끝내며, 종료와 동시에 녹화 파일을 <b>클립보드에 자동 복사</b>합니다. 설치 파일을 응용 프로그램 폴더로 끌어다 놓으면 설치가 끝나고 메뉴 막대 아이콘이 생깁니다.",
        ],
        "s5_table": table(["단계", "macOS 기본 화면 기록", "CokacRecorder"],
            [["시작", "⌘⇧5 → 도구 막대 → 녹화 버튼", "⌃⌥⌘R 단축키 한 번 (메뉴 막대 아이콘 클릭도 가능)"],
             ["종료", "메뉴 막대 정지 버튼 클릭", "같은 단축키 한 번"],
             ["파일 전달", "바탕 화면 파일 우클릭 → 복사 → 채팅창에 붙여넣기", "종료와 동시에 클립보드 자동 복사 → 그대로 붙여넣기"],
             ["품질 설정", "기본 기능에서는 설정 불가(영상 내 설명)", "해상도·프레임 수·코덱 선택 — 제작자는 1080p·15fps"],
             ["입력 흔적", "없음", "마우스 클릭·드래그·우클릭·스크롤 표시, 키 입력 표시, 시스템 소리·마이크"],
             ["자동화", "없음", "로그인 시 자동 실행, 디스크 10GB 미만일 때 자동 중지"]]
        ),
        "s5_note": "macOS 기본 기록 단계와 “품질 설정 불가”는 영상 내 제작자 설명 기준입니다. CokacRecorder는 macOS 앱이며, 영상 설명 링크는 <code>kstost.github.io/CokacRecorder/</code>입니다.",
        "s6_title": "코각 레코더 설정 투어 (5:56–8:29)",
        "s6_p": [
            "설정 창은 General · Shortcut · Recording · Storage 네 탭입니다. 제작자가 “중요하다”고 짚은 항목을 화면과 발화에서 정리했습니다.",
        ],
        "s6_tables": [
            ("General · Shortcut", table(["항목", "영상에서 설명한 내용"],
                [["녹화 후 클립보드 자동 복사", "끄고 켤 수 있음 — 이 앱의 핵심 편의 기능"],
                 ["메뉴 막대 녹화 시간 표시", "녹화 중 경과 시간을 메뉴 막대에 보여 줄지 선택"],
                 ["로그인 시 자동 실행", "Mac을 켰을 때 자동 실행 여부"],
                 ["단축키", "기본 ⌃⌥⌘R, 원하는 조합으로 변경 가능. 다른 앱에 포커스가 있어도 동작"],
                 ["입력 모니터링", "Input Monitoring 허용 필요 (화면 표시)"]])),
            ("Recording — 제작자 권장 설정", table(["항목", "화면 표시 값"],
                [["Resolution", "Up to 1920×1080"],
                 ["Codec", "HEVC (H.265)"],
                 ["Frame rate", "15 fps"],
                 ["Show mouse pointer", "켬"],
                 ["Show mouse and trackpad gestures", "켬 — 클릭 노란 원·‘클릭’, 드래그 파란 선·드롭 초록 원, 우클릭 노란 표시, 스크롤 보라 표시와 방향"],
                 ["Show keystrokes", "켬 — Horizontal position 1/20 (Left), Vertical position 20/20 (Top), Text size 22 pt"],
                 ["오디오", "시스템 소리와 마이크 함께 녹음 (마이크를 켜면 설명까지 담김)"],
                 ["Records / Format", "The display under the mouse pointer / MP4 (HEVC, AAC)"]])),
            ("Storage", table(["항목", "영상에서 설명한 내용"],
                [["저장 위치", "지정 가능 — 제작자는 바탕 화면으로 사용"],
                 ["폴더 열기", "⌃⌥⌘F로 저장 폴더를 Finder에서 열기"],
                 ["디스크 자동 중지", "남은 공간이 10GB 아래로 내려가면 녹화를 자동으로 멈춤"]]))],

        "s6_why": "제작자의 이유: AI가 영상을 처리해야 하므로 <b>과하게 큰 영상은 도움이 안 된다</b>며 1080p·15fps로 설정합니다. 키 입력 표시는 화면을 가리지 않도록 <b>상단 맨 위</b>에 두고, AI가 화면만 보고도 어떤 키를 눌렀는지 알 수 있게 합니다. 클릭·드래그·스크롤 표시도 AI가 조작을 파악하는 데 보탬이 된다고 말합니다.",
        "s6_rec_cap": "<b>6:55</b> Recording 탭 — Up to 1920×1080, HEVC (H.265), 15 fps, 마우스 포인터·제스처 표시 켬.",
        "s6_keys_cap": "<b>7:50</b> Keystrokes — 표시 켬, 가로 1/20 Left, 세로 20/20 Top, 22 pt.",
        "s6_note": "설정 창 문구는 영어 UI 그대로 옮겼고, 항목 설명은 제작자 발화를 번역·요약한 것입니다. 이 페이지에서 CokacRecorder를 직접 설치·실행해 검증하지는 않았습니다.",
        "s7_title": "영상 해부",
        "s7_p": "제작 방식은 화면 녹화가 대부분이며, 도입부 손글씨 실사 클립과 짧은 3D 타이틀 카드가 섞입니다. 자막·노란 콜아웃·원형 강조는 편집 오버레이입니다. 아래 수치는 rea-video 자동 분해 결과입니다.",
        "s7_table": table(["시간", "비중", "분류", "내용"], [
            ["529.1 s", "96.96%", "code / template render", "픽셀 통계상 코드·템플릿 렌더로 분류 — 실제로는 ChatGPT 웹, filebox(Chrome), Codex 데스크탑, CokacRecorder 설정 등 UI 화면 녹화가 대부분"],
            ["15.23 s", "2.79%", "3D render", "모션 타이틀 카드(‘녹화. 정지. 붙V’ 등) — 픽셀 통계 기준"],
            ["1.37 s", "0.25%", "static hold", "정지 화면 유지 구간"],
        ]),
        "s7_note": SHOT_NOTE,
        "s7_ch_title": "내레이션 기준 구간",
        "s7_chapters": [("0:00–1:24", "손글씨 판독 데모", "나무 위에 쓴 글씨를 ChatGPT에 첨부 → ‘구두 닦는 노인’ 오답 → 천천히 다시 쓴 영상 → ‘코드 깎는 노인’ 정정"),
                         ("1:24–2:23", "비디오 언더스탠딩 소개", "화면+소리 복합 분석, ChatGPT 웹·Codex 데스크탑·API에서 사용 가능하다는 설명"),
                         ("2:23–3:45", "스크린샷의 한계와 filebox", "정적 이미지로는 시간적 상태를 못 담는다 → filebox 잘라내기·붙여넣기 잔상 버그 소개"),
                         ("3:45–4:43", "CokacRecorder 소개·설치", "⌃⌥⌘R 시작·종료, 종료 시 클립보드 자동 복사, 응용 프로그램 폴더로 드래그 설치"),
                         ("4:43–5:56", "잔상 버그 녹화 → Codex 진단 → 수정", "마이크 설명 포함 녹화, Codex에 붙여넣기, 40초 뒤 타임스탬프 진단, 수정 후 정상 확인"),
                         ("5:56–8:29", "CokacRecorder 설정", "General·Shortcut·Recording·Storage — 1080p·15fps, 마우스·키 입력 표시, 오디오, 저장·10GB 자동 중지"),
                         ("8:29–9:06", "활용과 마무리", "영상 클립 준비·기록 용도, 영상 이해 능력과의 시너지, 구독·좋아요 요청")],
        "s7_frames_title": "프레임 표본",
        "s8_title": "출처·면책",
        "s8_p": [
            "원본 영상은 <a href='https://youtu.be/JeUdBY3GJNM' target='_blank' rel='noopener'>https://youtu.be/JeUdBY3GJNM</a> (비디오언더스탠딩 | 코드깎는 노인, 2026.12.17 공개, 9:06)입니다.",
            "언급된 앱 링크: <a href='https://kstost.github.io/CokacRecorder/' target='_blank' rel='noopener'>kstost.github.io/CokacRecorder</a>. 등장하는 모델·서비스 이름(GPT 6.3 Astra, GPT-6.3 Astra Medium)은 영상 화면과 발화에 나온 표기입니다.",
            "이 페이지는 영상을 공부 목적으로 해부한 비공식 정리이며, 제작자·OpenAI와 무관합니다. 수치와 화면 내용은 영상 속 발화·화면 표시를 옮긴 것이고, 성능·가용성·버그 수정 여부를 독립적으로 검증하지 않았습니다.",
            "프레임은 원본 영상에서 추출해 하단 자막 밴드를 잘라낸 인용 이미지입니다. 원본 mp4는 이 사이트에 호스팅하지 않으며, 권리자의 요청이 있으면 프레임을 내리겠습니다.",
        ],
        "transcript_title": "원문 자막 (한국어)",
        "transcript_note": "영상의 한국어 자막을 문단 단위로 정리한 원문입니다. 자동 자막이라 오인식이 있을 수 있으니 본문과 대조해 읽으세요.",
        "footer_left": "원본 영상: <a href='https://youtu.be/JeUdBY3GJNM' target='_blank' rel='noopener'>비디오언더스탠딩 | 코드깎는 노인</a><br>영상 해부: rea-video · 정리: dogebi",
        "footer_right": "수치는 영상 발화·화면 표시 인용이며 독립 검증하지 않았습니다.<br>2026.12.17 · 스냅샷",
    },
    "en": {
        "lang": "en", "name": "English", "home": "../", "prefix": "../",
        "title": "Catching vibe-coding bugs with GPT 6.3 Astra — video teardown",
        "desc": "Teardown of a Korean video on GPT 6.3 Astra video understanding and a CokacRecorder → Codex workflow for explaining vibe-coding bugs with a screen recording.",
        "topbar": "Video teardown note / 2026.12.17",
        "kicker": "Video understanding · Vibe coding · CokacRecorder",
        "h1": "Catching vibe-coding bugs<br>with a <em>single video</em>",
        "lede": "GPT 6.3 Astra is presented as a model that reads screen and sound together — “video understanding.” The video first demonstrates it on handwritten letters, then shows a real workflow: record a bug (a ghost file left behind by cut-and-paste), paste it into Codex, read the timestamped diagnosis and apply the fix.",
        "meta": [
            ("Source", "비디오언더스탠딩 | 코드깎는 노인<br>“GPT 6.3 Astra로 바이브코딩 버그를 단숨에 잡는 혁신적인 워크플로우”"),
            ("Published", "2026.12.17 · 66 views · 5 likes (at capture)"),
            ("Tools shown", "ChatGPT web · Codex desktop · CokacRecorder (macOS)"),
            ("Video", "9:06 (546 s) · 1920×1080 60 fps"),
        ],
        "toc": ["Summary", "Understanding demo", "Why video", "Ghost-bug demo", "Record → paste", "Settings tour", "Production", "Sources"],
        "kpis": [("9:06", "Runtime (546 s)"), ("3m 11s → 1m 37s", "Handwriting read time, first and second try"), ("40s", "Codex video diagnosis shown on screen"), ("1080p · 15fps", "Recording preset the author uses")],
        "s1_title": "One-line summary",
        "s1_p": [
            "The video makes two claims. First, GPT 6.3 Astra’s <b>video understanding</b> tracks a fingertip frame by frame and reads screen and sound together to infer intent. Second, connecting that to <b>vibe-coding debugging</b> lets you describe a time-based bug — “I clicked and an element appeared then vanished” — with <b>one screen recording</b> instead of prose or a screenshot.",
            "The author records a ghost-file bug in his file manager <code>filebox</code> with <b>CokacRecorder</b>, pastes the clip into Codex, and shows Codex returning a 00:00–00:32 breakdown in 40 seconds before the bug is fixed and verified.",
        ],
        "wf_cap": "The loop the video demonstrates — record, auto-copy, paste, timestamped diagnosis, fix (redrawn as a diagram)",
        "wf_aria": "Five-step workflow: record symptom, auto-copy to clipboard, paste into Codex, timestamped diagnosis, fix and verify",
        "wf_nodes": [["Record", "symptom"], ["Auto-copy", "clipboard"], ["Paste into", "Codex"], ["Timestamped", "diagnosis"], ["Fix &", "verify"]],
        "s2_title": "Video-understanding demo: the same phrase, read twice",
        "s2_p": [
            "In the opening (0:00–1:24) the author films a finger writing letters on a wooden surface, attaches the clip to ChatGPT and only writes “확인해” (take a look). The model observes a right index finger moving on wood with tapping and scraping sounds, then says it looks like writing. Asked which letters, it says it will <b>track the fingertip position frame by frame</b> and analyse the trajectory.",
            "The first read (3m 11s) is <b>“구두 닦는 노인”</b> (“an old man polishing shoes”); the model itself notes that the trailing “는 노인” is fairly clear but overlapping strokes at the front make it uncertain. A second, slower recording (IMG_0157.MOV) of the same phrase is read as <b>“코드 깎는 노인”</b> (“the old man who carves code”) in 1m 37s, with the trajectory <b>코 → 드 → 깎 → 는 → 노 → 인</b>, and the model corrects its earlier misread.",
        ],
        "read_title": "On-screen processing times (3m 11s / 1m 37s / Worked for 40s)",
        "read_aria": "Processing time bars: ChatGPT first read 3m 11s, second read 1m 37s, Codex video diagnosis 40s",
        "read_rows": [("ChatGPT read #1", "3m 11s", 191), ("ChatGPT read #2", "1m 37s", 97), ("Codex video diagnosis", "40s", 40)],
        "read_cap": "Processing times printed on screen, compared in seconds. Network, model and load conditions can change them.",
        "demo_table": table(
            ["", "First clip", "Second clip"],
            [["Prompt", "Clip attached + “확인해”", "IMG_0157.MOV + “이건 어떤지 확인해봐.”"],
             ["Read", "Guessed “구두 닦는 노인” — trailing “는 노인” fairly clear, overlapped front strokes lower confidence", "“코드 깎는 노인” — fingertip path 코 → 드 → 깎 → 는 → 노 → 인"],
             ["On-screen time", "3m 11s", "1m 37s"],
             ["Model label", "GPT-6.3 Astra Medium", "GPT-6.3 Astra Medium"]]
        ),
        "demo_cap": "<b>1:24</b> ChatGPT web — the corrected read on the second clip. The burned-in Korean subtitle band at the bottom was cropped out.",
        "demo_note": "The author says the feature appears to be available in ChatGPT web, Codex desktop and the API (1:41–1:46). That availability claim was not independently checked for this page.",
        "s3_title": "Why video: a screenshot is static",
        "s3_p": [
            "When discussing a vibe-coded UI with an AI, we normally paste a screenshot. A screenshot holds one instant. State changes over time — “I pressed something, an element appeared and then disappeared” — are hard to convey that way.",
            "Recording the symptom as a video conveys the situation itself instead of describing it in words. The <code>filebox</code> case below is the example.",
        ],
        "s3_rows": [
            ("Screenshot", "Captures one resulting state. No timing, no sound, no order of clicks and keystrokes."),
            ("Screen recording", "Carries transitions (appear → vanish), clicks, drags, scrolls, keystrokes, system audio and narration in one clip."),
            ("What the AI gets", "Per-frame trajectories and timestamps — Codex says “focus changed at 00:12–00:16.”"),
        ],
        "s4_title": "Ghost-bug demo: cut-and-paste in filebox",
        "s4_p": [
            "The author’s file manager <code>filebox</code> moves files between two panels with cut and paste. Normally <code>file.mp4</code> (2.1 GB) moves cleanly to the other panel.",
            "The bug: cut → paste, then move focus elsewhere before the move finishes. A <b>dim ghost row</b> stays in the source panel. The move has completed, yet a faded <code>file.mp4</code> remains until the page is refreshed.",
        ],
        "s4_steps": [
            "Cut <code>file.mp4</code> in the left panel",
            "Paste into the right panel",
            "Move focus elsewhere before the move finishes",
            "A dim <code>file.mp4</code> ghost remains in the source panel and only clears on refresh",
        ],
        "s4_mid": "The author records this with <b>CokacRecorder</b> while explaining it through the microphone. When recording stops, the clip is already on the clipboard; he pastes it into the Codex window, sets the model to <b>GPT 6.3 Astra</b> and asks it to take a look.",
        "codex_quote": "This is a bug where changing focus during a file move leaves a ghost file in the source panel. … after the move completes, file.mp4 still lingers dimmed in the source panel … refreshing clears the ghost",
        "codex_quote_by": "Quoted from Codex’s response (translated) · 5:46 screen · after 40 s of processing",
        "s4_res": table(["Range", "What Codex read from the video"],
            [["00:00–00:08", "File move completes normally"],
             ["00:12–00:16", "Focus changes right after paste, before the move finishes"],
             ["00:16–00:30", "After completion, file.mp4 still lingers dimmed in the source panel"],
             ["00:32", "Refreshing clears the ghost"]]),
        "s4_end": "Codex notes it needs to inspect the code for the exact cause, then the author asks it to fix the bug and confirms the fixed result works (5:47–5:54).",
        "filebox_cap": "<b>2:40</b> filebox — dim file.mp4 (2.1 GB) ghost in the left “내 파일 > data > fol” panel, moved file.mp4 in the right “내 파일 > data2” panel. Bottom subtitles were cropped; the on-screen callout is part of the video.",
        "codex_cap": "<b>5:46</b> Codex desktop — GPT-6.3 Astra Medium returns a timestamped diagnosis of the CokacRecorder clip in 40 s.",
        "s5_title": "From recording to paste: macOS built-in vs CokacRecorder",
        "s5_p": [
            "With the built-in macOS recorder you press ⌘⇧5 to show the toolbar, click record, stop via the menu-bar button, find the file on the Desktop, right-click → Copy, then paste into the AI chat.",
            "The author’s <b>CokacRecorder</b> starts and stops with one shortcut, <b>⌃⌥⌘R</b>, and immediately puts the finished recording on the <b>clipboard</b>. Installation is dragging the app from the downloaded image into Applications; a menu-bar icon appears.",
        ],
        "s5_table": table(["Step", "macOS built-in recorder", "CokacRecorder"],
            [["Start", "⌘⇧5 → toolbar → record button", "One ⌃⌥⌘R press (or menu-bar icon click)"],
             ["Stop", "Click the stop button in the menu bar", "Same shortcut again"],
             ["Hand-off", "Right-click Desktop file → Copy → paste in the chat", "Auto-copied to clipboard on stop → paste directly"],
             ["Quality", "Not configurable in the built-in tool (per video)", "Resolution, frame rate, codec — the author uses 1080p · 15fps"],
             ["Input traces", "None", "Click, drag, right-click, scroll overlays; keystroke display; system audio + microphone"],
             ["Automation", "None", "Launch at login; auto-stop below 10 GB free disk"]]
        ),
        "s5_note": "The built-in macOS steps and the “not configurable” remark are the author’s description in the video. CokacRecorder is a macOS app; the link in the description is <code>kstost.github.io/CokacRecorder/</code>.",
        "s6_title": "CokacRecorder settings tour (5:56–8:29)",
        "s6_p": [
            "The settings window has four tabs: General, Shortcut, Recording and Storage. Below are the items the author highlights, read from the screen and his narration.",
        ],
        "s6_tables": [
            ("General · Shortcut", table(["Item", "What the video explains"],
                [["Auto-copy to clipboard after recording", "Can be toggled; the app’s core convenience"],
                 ["Show recording time in menu bar", "Whether elapsed recording time appears in the menu bar"],
                 ["Launch at login", "Start automatically when the Mac boots"],
                 ["Shortcut", "Default ⌃⌥⌘R, remappable; works while another app has focus"],
                 ["Input Monitoring", "Permission shown as allowed in the window"]])),
            ("Recording — the author’s preset", table(["Item", "Value on screen"],
                [["Resolution", "Up to 1920×1080"],
                 ["Codec", "HEVC (H.265)"],
                 ["Frame rate", "15 fps"],
                 ["Show mouse pointer", "On"],
                 ["Show mouse and trackpad gestures", "On — click yellow ripple + “클릭”; drag blue trail, drop green ring; right-click yellow; scroll purple with direction"],
                 ["Show keystrokes", "On — Horizontal position 1/20 (Left), Vertical position 20/20 (Top), Text size 22 pt"],
                 ["Audio", "System audio and microphone recorded together (mic adds narration)"],
                 ["Records / Format", "The display under the mouse pointer / MP4 (HEVC, AAC)"]])),
            ("Storage", table(["Item", "What the video explains"],
                [["Save location", "Configurable — the author uses the Desktop"],
                 ["Open folder", "⌃⌥⌘F reveals the save folder in Finder"],
                 ["Low-disk stop", "Recording stops automatically below 10 GB free"]]))],

        "s6_why": "Why these choices: the video is meant for AI processing, so an <b>overly large file does no good</b> — hence 1080p at 15 fps. He puts the keystroke display at the <b>very top</b> so it does not cover the screen and the AI can tell which keys were pressed from the pixels alone. Click, drag and scroll overlays likewise help the AI infer actions.",
        "s6_rec_cap": "<b>6:55</b> Recording tab — Up to 1920×1080, HEVC (H.265), 15 fps, pointer and gesture overlays on.",
        "s6_keys_cap": "<b>7:50</b> Keystrokes — display on, horizontal 1/20 Left, vertical 20/20 Top, 22 pt.",
        "s6_note": "UI labels are transcribed as shown in English; descriptions are translated/summarised from the author’s narration. CokacRecorder was not installed or run for this page.",
        "s7_title": "Video breakdown",
        "s7_p": "Production is mostly screen recording, plus a real-life handwriting clip in the opening and a short 3D title card. Subtitles, yellow callouts and circled highlights are edit-time overlays. Figures below come from the automatic rea-video breakdown.",
        "s7_table": table(["Time", "Share", "Class", "Content"], [
            ["529.1 s", "96.96%", "code / template render", "Classified as code/template render by pixel statistics — in practice most of it is screen-recorded UI: ChatGPT web, filebox (Chrome), Codex desktop, CokacRecorder settings"],
            ["15.23 s", "2.79%", "3D render", "Motion title cards (“녹화. 정지. 붙V”, etc.) per pixel statistics"],
            ["1.37 s", "0.25%", "static hold", "Held still frames"],
        ]),
        "s7_note": "44 shots over 545.7 s, average 12.4 s, confidence 0.674. 256 subtitle lines (entrance: hard in ×88, scale pop ×36, type-on ×5, fade in ×3, slide in ×1), 5 stickers; cut 11 · dissolve 16 · jump 13 · wipe 3. No VLM: pixel statistics only, so confidence is limited, and the classifier groups screen-recorded UI under code_render — the 97% is not literally code-drawn frames. The opening handwriting clip shows only a hand, no face.",
        "s7_ch_title": "Chapters by narration",
        "s7_chapters": [("0:00–1:24", "Handwriting read demo", "Clip attached to ChatGPT → wrong guess “구두 닦는 노인” → slower second clip → corrected “코드 깎는 노인”"),
                         ("1:24–2:23", "Video understanding intro", "Screen + sound analysis; availability claimed for ChatGPT web, Codex desktop and API"),
                         ("2:23–3:45", "Screenshot limits and filebox", "A static image cannot carry transient state; the cut/paste ghost bug is introduced"),
                         ("3:45–4:43", "CokacRecorder intro and install", "⌃⌥⌘R start/stop, auto-copy to clipboard on stop, drag the app to Applications"),
                         ("4:43–5:56", "Record bug → Codex diagnosis → fix", "Recorded with mic narration, pasted into Codex, 40 s timestamped diagnosis, fix verified"),
                         ("5:56–8:29", "CokacRecorder settings", "General, Shortcut, Recording, Storage — 1080p/15fps, pointer and keystroke overlays, audio, 10 GB auto-stop"),
                         ("8:29–9:06", "Uses and sign-off", "Preparing video clips, everyday recording, synergy with video understanding, subscribe/like request")],
        "s7_frames_title": "Frame samples",
        "s8_title": "Sources & disclaimer",
        "s8_p": [
            "Original video: <a href='https://youtu.be/JeUdBY3GJNM' target='_blank' rel='noopener'>https://youtu.be/JeUdBY3GJNM</a> (비디오언더스탠딩 | 코드깎는 노인, published 2026.12.17, 9:06).",
            "App link mentioned: <a href='https://kstost.github.io/CokacRecorder/' target='_blank' rel='noopener'>kstost.github.io/CokacRecorder</a>. Model and service names (GPT 6.3 Astra, GPT-6.3 Astra Medium) follow the on-screen and spoken labels in the video.",
            "This is an unofficial study teardown, not affiliated with the creator or OpenAI. Figures and screen contents are quoted from the video; performance, availability and whether the fix works were not independently tested.",
            "Frames are stills from the source video with the burned-in subtitle band cropped. The source mp4 is not hosted here; frames will be removed on a rights-holder request.",
        ],
        "transcript_title": "Original Korean captions",
        "transcript_note": "Korean auto-captions, grouped into paragraphs. Auto-captions can mis-hear words; compare against the body text.",
        "footer_left": "Original video: <a href='https://youtu.be/JeUdBY3GJNM' target='_blank' rel='noopener'>비디오언더스탠딩 | 코드깎는 노인</a><br>Teardown: rea-video · compiled by dogebi",
        "footer_right": "Figures are quoted from narration and on-screen text; not independently verified.<br>2026.12.17 · snapshot",
    },
    "zh": {
        "lang": "zh-CN", "name": "中文", "home": "../", "prefix": "../",
        "title": "用 GPT 6.3 Astra 抓 vibe coding 的 Bug — 视频拆解",
        "desc": "拆解韩国视频：GPT 6.3 Astra 的视频理解能力，以及用 CokacRecorder 录屏、粘贴到 Codex 定位并修复 vibe coding Bug 的工作流。",
        "topbar": "视频拆解笔记 / 2026.12.17",
        "kicker": "视频理解 · Vibe coding · CokacRecorder",
        "h1": "用一段视频<br>抓住 vibe coding 的<br><em>Bug</em>",
        "lede": "GPT 6.3 Astra 主打同时理解画面与声音的“视频理解（video understanding）”。视频先用手指写字的 Demo 展示这一能力，再演示真实工作流：录下 Bug 现象（剪切粘贴后残留的“鬼影文件”），粘贴进 Codex，得到带时间戳的诊断并完成修复。",
        "meta": [
            ("原视频", "비디오언더스탠딩 | 코드깎는 노인<br>《GPT 6.3 Astra로 바이브코딩 버그를 단숨에 잡는 혁신적인 워크플로우》"),
            ("发布", "2026.12.17 · 播放 66 · 点赞 5（抓取时）"),
            ("出现工具", "ChatGPT 网页 · Codex 桌面版 · CokacRecorder（macOS）"),
            ("视频", "9:06（546 秒）· 1920×1080 60fps"),
        ],
        "toc": ["一句话结论", "视频理解 Demo", "为什么用视频", "鬼影 Bug 实录", "录制 → 粘贴", "设置一览", "视频拆解", "来源与声明"],
        "kpis": [("9:06", "视频时长（546 秒）"), ("3m 11s → 1m 37s", "两次手写识读的处理时间"), ("40s", "Codex 视频诊断显示耗时"), ("1080p · 15fps", "作者使用的录屏设置")],
        "s1_title": "一句话结论",
        "s1_p": [
            "视频提出两点：其一，GPT 6.3 Astra 的<b>视频理解</b>能逐帧追踪指尖位置，并结合画面与声音推断意图；其二，把它用于 <b>vibe coding 调试</b>，就能用<b>一段录屏</b>代替文字或截图，描述“点了一下，元素出现又消失”这类随时间发生的 Bug。",
            "作者用 <b>CokacRecorder</b> 录下自己文件管理应用 <code>filebox</code> 的鬼影 Bug，粘贴进 Codex；Codex 在 40 秒内按 00:00–00:32 逐段列出原因，随后修复并验证通过。",
        ],
        "wf_cap": "视频展示的闭环 — 录制、自动复制、粘贴、时间戳诊断、修复验证（根据流程重绘的示意图）",
        "wf_aria": "五步工作流：录制现象、自动复制到剪贴板、粘贴到 Codex、时间戳诊断、修复并验证",
        "wf_nodes": [["录制", "现象"], ["自动复制", "到剪贴板"], ["粘贴到", "Codex"], ["时间戳", "诊断"], ["修复并", "验证"]],
        "s2_title": "视频理解 Demo：同一句话，两次识读",
        "s2_p": [
            "开头（0:00–1:24）作者拍下手指在木面上写字的画面，附给 ChatGPT，只写“확인해”（看看）。模型指出右手食指在木面上移动，有敲击或刮擦声，之后判断像是在写字；被问写了什么字时，它说会<b>逐帧追踪指尖位置</b>、分析移动轨迹。",
            "第一次识读耗时 3m 11s，答案为<b>“구두 닦는 노인”</b>（擦皮鞋的老人）；模型自己说明后面的“는 노인”较清晰，但前部笔画重叠，无法确定。作者把同一句慢慢逐字重写后上传第二段视频（IMG_0157.MOV），模型 1m 37s 后读成<b>“코드 깎는 노인”</b>，轨迹为 <b>코 → 드 → 깎 → 는 → 노 → 인</b>，并纠正了上一次的误读。",
        ],
        "read_title": "画面显示的处理时间（3m 11s / 1m 37s / Worked for 40s）",
        "read_aria": "处理时间对比条形图：ChatGPT 第一次 3 分 11 秒，第二次 1 分 37 秒，Codex 视频诊断 40 秒",
        "read_rows": [("ChatGPT 第一次识读", "3m 11s", 191), ("ChatGPT 第二次识读", "1m 37s", 97), ("Codex 视频诊断", "40s", 40)],
        "read_cap": "把画面显示的处理时间换算成秒比较。网络、模型与负载条件不同会变化。",
        "demo_table": table(
            ["", "第一段视频", "第二段视频"],
            [["提问", "附件 + “확인해”", "IMG_0157.MOV + “이건 어떤지 확인해봐.”"],
             ["识读", "推测为“구두 닦는 노인” — 末尾“는 노인”较清晰，前部笔画重叠，不确定", "“코드 깎는 노인” — 指尖轨迹 코 → 드 → 깎 → 는 → 노 → 인"],
             ["画面耗时", "처리 3m 11s", "처리 1m 37s"],
             ["模型标识", "GPT-6.3 Astra Medium", "GPT-6.3 Astra Medium"]]
        ),
        "demo_cap": "<b>1:24</b> ChatGPT 网页 — 第二段视频的更正回复。底部烧录的韩文字幕带已裁掉。",
        "demo_note": "作者称该功能“似乎可在 ChatGPT 网页、Codex 桌面版和 API 中使用”（1:41–1:46）。本页未独立核实这一可用性说法。",
        "s3_title": "为什么需要视频：截图是静态的",
        "s3_p": [
            "在 vibe coding 中向 AI 描述界面时，通常截图粘贴。但截图只保留一个瞬间；“按了某个东西后元素出现又消失”这类<b>随时间变化的状态</b>很难说明。",
            "作者说这时把现象录成视频，就能用视频本身代替口头描述。下面的 <code>filebox</code> 就是例子。",
        ],
        "s3_rows": [
            ("截图", "只能留下一个结果状态，没有时间顺序、声音、光标与按键过程。"),
            ("录屏视频", "同时记录“出现→消失”的过渡、点击·拖拽·滚动、按键、系统声音与旁白。"),
            ("AI 获得什么", "逐帧轨迹与时间戳 — Codex 能指出“00:12–00:16 焦点被切换”这类区间原因。"),
        ],
        "s4_title": "鬼影 Bug 实录：filebox 的剪切·粘贴",
        "s4_p": [
            "作者正在做的文件管理应用 <code>filebox</code> 通过剪切、粘贴在两个面板间移动文件。<code>file.mp4</code>（2.1 GB）正常会移动到另一侧。",
            "Bug 出现在：剪切 → 粘贴后，文件移动尚未完成的瞬间把焦点移到别处，<b>原面板会残留灰淡的鬼影行</b>。文件已经移动完成，但发灰的 <code>file.mp4</code> 仍在，刷新后才会消失。",
        ],
        "s4_steps": [
            "在左侧面板剪切 <code>file.mp4</code>",
            "粘贴到右侧面板",
            "在移动完成前把焦点移到别处",
            "原面板残留灰淡的 <code>file.mp4</code>，刷新后才消失",
        ],
        "s4_mid": "作者用 <b>CokacRecorder</b> 录下操作，并通过麦克风同步讲解。录制结束，文件自动复制到剪贴板；他直接粘贴到 Codex 窗口，把模型设为 <b>GPT 6.3 Astra</b>，只输入“확인해”请求查看。",
        "codex_quote": "这是一个在文件移动过程中切换焦点、导致原面板残留文件鬼影的 Bug。……移动完成后，file.mp4 仍灰淡地留在原面板……刷新后鬼影消失",
        "codex_quote_by": "引自 Codex 回复（翻译）· 5:46 画面 · 处理 40 秒后",
        "s4_res": table(["时间区间", "Codex 从视频中读到的内容"],
            [["00:00–00:08", "文件正常移动完成"],
             ["00:12–00:16", "粘贴后、移动完成前焦点发生变化"],
             ["00:16–00:30", "移动完成后原面板仍灰淡地残留 file.mp4"],
             ["00:32", "刷新后鬼影消失"]]),
        "s4_end": "Codex 表示需要检查代码确认确切原因；随后作者让它修复，并展示了修复后正常工作的结果（5:47–5:54）。",
        "filebox_cap": "<b>2:40</b> filebox — 左侧“내 파일 > data > fol”残留灰淡的 file.mp4（2.1 GB），右侧“내 파일 > data2”是已移动的 file.mp4。底部字幕已裁掉；画面上的标注是该视频自带的。",
        "codex_cap": "<b>5:46</b> Codex 桌面版 — GPT-6.3 Astra Medium 用 40 秒给出 CokacRecorder 录制视频的分段诊断。",
        "s5_title": "从录制到粘贴：macOS 自带录屏 vs CokacRecorder",
        "s5_p": [
            "macOS 自带录屏要按 ⌘⇧5 调出工具条 → 点录制 → 在菜单栏点停止 → 到桌面找文件 → 右键“复制” → 再粘贴到 AI 聊天框。",
            "作者介绍的 <b>CokacRecorder（코각 레코더）</b> 用一个快捷键 <b>⌃⌥⌘R</b> 开始，再按一次结束，结束时录制的视频<b>自动复制到剪贴板</b>。把下载的应用拖进“应用程序”文件夹即可安装，菜单栏会出现图标。",
        ],
        "s5_table": table(["步骤", "macOS 自带录屏", "CokacRecorder"],
            [["开始", "⌘⇧5 → 工具条 → 录制按钮", "按一次 ⌃⌥⌘R（也可点菜单栏图标）"],
             ["结束", "点菜单栏停止按钮", "再按同一快捷键"],
             ["传给 AI", "右键桌面文件 → 复制 → 粘贴到聊天框", "结束时自动复制到剪贴板 → 直接粘贴"],
             ["画质设置", "自带功能中无法设置（视频所述）", "分辨率、帧率、编码可选 — 作者用 1080p · 15fps"],
             ["操作痕迹", "无", "鼠标点击·拖拽·右键·滚动叠加，按键显示，系统声音与麦克风"],
             ["自动化", "无", "登录时自动启动，剩余磁盘低于 10GB 自动停止"]]
        ),
        "s5_note": "macOS 自带录屏步骤与“无法设置画质”是视频中作者的说法。CokacRecorder 是 macOS 应用，简介链接为 <code>kstost.github.io/CokacRecorder/</code>。",
        "s6_title": "CokacRecorder 设置一览（5:56–8:29）",
        "s6_p": [
            "设置窗口有 General、Shortcut、Recording、Storage 四个标签。下面按作者强调的项目，从画面和讲解中整理。",
        ],
        "s6_tables": [
            ("General · Shortcut", table(["项目", "视频说明"],
                [["录制后自动复制到剪贴板", "可开关 — 这个应用的核心便利"],
                 ["菜单栏显示录制时间", "录制时是否在菜单栏显示已用时间"],
                 ["登录时自动启动", "开机后是否自动运行"],
                 ["快捷键", "默认 ⌃⌥⌘R，可改为任意组合；其他应用获得焦点时也生效"],
                 ["输入监控", "窗口显示 Input Monitoring 已允许"]])),
            ("Recording — 作者的推荐设置", table(["项目", "画面显示的值"],
                [["Resolution", "Up to 1920×1080"],
                 ["Codec", "HEVC (H.265)"],
                 ["Frame rate", "15 fps"],
                 ["Show mouse pointer", "开"],
                 ["Show mouse and trackpad gestures", "开 — 点击黄色圆点+“클릭”，拖拽蓝色轨迹、放下绿色圆点，右键黄色标记，滚动紫色标记并显示方向"],
                 ["Show keystrokes", "开 — Horizontal position 1/20 (Left)，Vertical position 20/20 (Top)，Text size 22 pt"],
                 ["音频", "系统声音与麦克风一起录（开麦克风可同步讲解）"],
                 ["Records / Format", "The display under the mouse pointer / MP4 (HEVC, AAC)"]])),
            ("Storage", table(["项目", "视频说明"],
                [["保存位置", "可指定 — 作者用桌面"],
                 ["打开文件夹", "⌃⌥⌘F 在 Finder 中打开保存文件夹"],
                 ["磁盘不足自动停止", "剩余空间低于 10GB 时自动停止录制"]]))],

        "s6_why": "作者的理由：视频要交给 AI 处理，<b>文件过大没有好处</b>，所以设为 1080p、15fps。按键显示放在<b>屏幕最上方</b>，既不遮挡画面，也让 AI 只看画面就知道按了什么键。点击、拖拽、滚动标记同样有助于 AI 理解操作。",
        "s6_rec_cap": "<b>6:55</b> Recording 标签 — Up to 1920×1080、HEVC (H.265)、15 fps，鼠标指针与手势显示开启。",
        "s6_keys_cap": "<b>7:50</b> Keystrokes — 显示开启，横向 1/20 Left，纵向 20/20 Top，22 pt。",
        "s6_note": "设置界面英文照录，说明由作者讲解翻译整理。本页没有安装或运行 CokacRecorder 进行验证。",
        "s7_title": "视频拆解",
        "s7_p": "制作方式以录屏为主，开头有手指写字的实拍片段和一段 3D 标题卡。字幕、黄色标注与圈选高亮为后期叠加。下方数据来自 rea-video 自动拆解。",
        "s7_table": table(["时长", "占比", "分类", "内容"], [
            ["529.1 s", "96.96%", "code / template render", "像素统计归类为代码/模板渲染 — 实际大部分是 UI 录屏：ChatGPT 网页、filebox（Chrome）、Codex 桌面版、CokacRecorder 设置"],
            ["15.23 s", "2.79%", "3D render", "动态标题卡（“녹화. 정지. 붙V”等）— 像素统计口径"],
            ["1.37 s", "0.25%", "static hold", "静止画面停留"],
        ]),
        "s7_note": "共 44 个镜头，545.7 秒，平均 12.4 秒，置信度 0.674。字幕 256 行（入场效果：hard in 88 · scale pop 36 · type-on 5 · fade in 3 · slide in 1），贴纸 5 个；切 11 · 叠化 16 · 跳切 13 · 划变 3。未用 VLM，仅按像素统计分类，置信度有限；分类器会把 UI 录屏归入 code_render，所以 97% 并不等于全部是代码绘制的画面。开场手写片段只露手、不露脸。",
        "s7_ch_title": "按旁白划分的段落",
        "s7_chapters": [("0:00–1:24", "手写识读 Demo", "把木面写字视频附给 ChatGPT → 误读“구두 닦는 노인” → 重录慢写视频 → 更正为“코드 깎는 노인”"),
                         ("1:24–2:23", "视频理解功能介绍", "画面+声音综合分析；称可在 ChatGPT 网页、Codex 桌面版与 API 使用"),
                         ("2:23–3:45", "截图的局限与 filebox", "静态图无法表达时间状态 → 引出 filebox 剪切粘贴鬼影 Bug"),
                         ("3:45–4:43", "CokacRecorder 介绍与安装", "⌃⌥⌘R 开始/结束、结束即复制到剪贴板、拖进应用程序文件夹安装"),
                         ("4:43–5:56", "录制鬼影 Bug → Codex 诊断 → 修复", "带麦克风讲解录制、粘贴到 Codex、40 秒分段诊断、修复后验证正常"),
                         ("5:56–8:29", "CokacRecorder 设置", "General·Shortcut·Recording·Storage — 1080p/15fps、鼠标与按键显示、音频、10GB 自动停止"),
                         ("8:29–9:06", "用途与结尾", "准备视频片段、日常记录、与视频理解能力的结合，请求订阅点赞")],
        "s7_frames_title": "画面样本",
        "s8_title": "来源与声明",
        "s8_p": [
            "原视频：<a href='https://youtu.be/JeUdBY3GJNM' target='_blank' rel='noopener'>https://youtu.be/JeUdBY3GJNM</a>（비디오언더스탠딩 | 코드깎는 노인，2026.12.17 发布，9:06）。",
            "提到的应用链接：<a href='https://kstost.github.io/CokacRecorder/' target='_blank' rel='noopener'>kstost.github.io/CokacRecorder</a>。模型与服务名称（GPT 6.3 Astra、GPT-6.3 Astra Medium）沿用视频画面与旁白的写法。",
            "本页是非官方学习用拆解，与作者及 OpenAI 无关。数字和画面内容引自视频；性能、可用性与修复是否有效未独立验证。",
            "画面为从原视频截取的引用帧，已裁掉底部烧录字幕。原 mp4 不在本站托管；权利人提出要求会立即移除。",
        ],
        "transcript_title": "韩语原文字幕",
        "transcript_note": "视频韩语自动字幕按段落整理，自动字幕可能有误听，请与正文对照阅读。",
        "footer_left": "原视频：<a href='https://youtu.be/JeUdBY3GJNM' target='_blank' rel='noopener'>비디오언더스탠딩 | 코드깎는 노인</a><br>拆解：rea-video · 整理：dogebi",
        "footer_right": "数据引自视频旁白与画面文字，未经独立验证。<br>2026.12.17 · 快照",
    },
    "ja": {
        "lang": "ja", "name": "日本語", "home": "../", "prefix": "../",
        "title": "GPT 6.3 Astraでバイブコーディングのバグを掴む — 動画分解",
        "desc": "GPT 6.3 Astraのビデオアンダースタンディングと、CokacRecorderで録画したバグをCodexに貼り付けて診断・修正するワークフローの動画分解。",
        "topbar": "動画分解ノート / 2026.12.17",
        "kicker": "ビデオアンダースタンディング · バイブコーディング · CokacRecorder",
        "h1": "動画1本で<br>バイブコーディングの<br><em>バグを掴む</em>",
        "lede": "GPT 6.3 Astraは画面と音を一緒に読む「ビデオアンダースタンディング」を掲げます。この動画は指で書いた文字の読み取りデモでその能力を示したあと、実際のワークフローを紹介します。バグ症状（カット＆ペースト後に残るゴーストファイル）を画面録画で撮り、Codexに貼り付けてタイムスタンプ付きの診断を受け、修正まで至ります。",
        "meta": [
            ("元動画", "비디오언더스탠딩 | 코드깎는 노인<br>「GPT 6.3 아스트라로 바이브코딩 버그를 단숨에 잡는 혁신적인 워크플로우」"),
            ("公開", "2026.12.17 · 再生 66 · 高評価 5（取得時）"),
            ("登場ツール", "ChatGPT Web · Codex デスクトップ · CokacRecorder（macOS）"),
            ("動画", "9:06（546秒）· 1920×1080 60fps"),
        ],
        "toc": ["一行まとめ", "理解デモ", "なぜ動画か", "ゴーストバグ実演", "録画→貼り付け", "設定ツアー", "動画分解", "出典・免責"],
        "kpis": [("9:06", "動画の長さ（546秒）"), ("3m 11s → 1m 37s", "手書き読み取り 1回目・2回目の処理時間"), ("40s", "Codexの動画診断に表示された時間"), ("1080p · 15fps", "作者が使う録画設定")],
        "s1_title": "一行まとめ",
        "s1_p": [
            "動画の主張は二つ。第一に、GPT 6.3 Astraの<b>ビデオアンダースタンディング</b>はフレームごとに指先の動きを追い、画面と音を合わせて意図を推論します。第二に、それを<b>バイブコーディングのデバッグ</b>に繋げると、「押したら要素が出て消えた」のような時間に依存するバグを、文章やスクリーンショットではなく<b>録画動画1本</b>で説明できます。",
            "作者はファイル管理アプリ <code>filebox</code> のゴーストバグを <b>CokacRecorder</b> で録音・録画してCodexに貼り付け、Codexが40秒で00:00〜00:32を区間ごとに整理し、その後修正して動作確認する様子を見せます。",
        ],
        "wf_cap": "動画が示すループ — 録画、自動コピー、貼り付け、タイムスタンプ診断、修正（制作ワークフローを図示）",
        "wf_aria": "5ステップのワークフロー：症状を録画、クリップボードへ自動コピー、Codexに貼り付け、タイムスタンプ診断、修正・検証",
        "wf_nodes": [["症状を", "録画"], ["クリップボード", "へ自動コピー"], ["Codexに", "貼り付け"], ["タイムスタンプ", "診断"], ["修正・", "検証"]],
        "s2_title": "ビデオアンダースタンディング実演：同じ言葉、2回の読み取り",
        "s2_p": [
            "冒頭（0:00〜1:24）で作者は、指で木の表面に文字を書く様子を撮影してChatGPTに添付し、「확인해（確認して）」とだけ送ります。モデルは右手人差し指が木の上を動き、叩く・こする音がすると観察し、文字を書いているようだと答えます。何の文字かと尋ねると、<b>人差し指の先端位置をフレームごとに追跡</b>し、移動軌跡を分析すると述べます。",
            "1回目の読み取りは3m 11sで<b>「구두 닦는 노인」</b>（靴磨きの老人）。モデル自身が「後ろの『는 노인』は比較的はっきりしているが、前半は画が重なっていて確信が持てない」と述べました。同じ文をゆっくり1文字ずつ書き直した2本目の動画（IMG_0157.MOV）を渡すと、1m 37sで<b>「코드 깎는 노인」</b>（コードを削る老人）と読み取り、軌跡を<b>코 → 드 → 깎 → 는 → 노 → 인</b>と示して、前回の誤読を訂正しました。",
        ],
        "read_title": "画面に表示された処理時間（3m 11s / 1m 37s / Worked for 40s）",
        "read_aria": "処理時間の比較バー：ChatGPT 1回目 3分11秒、2回目 1分37秒、Codex動画診断 40秒",
        "read_rows": [("ChatGPT 1回目の読み取り", "3m 11s", 191), ("ChatGPT 2回目の読み取り", "1m 37s", 97), ("Codexの動画診断", "40s", 40)],
        "read_cap": "画面に表示された処理時間を秒に換算して比較。ネットワーク・モデル・負荷の条件で変わります。",
        "demo_table": table(
            ["区分", "1本目の動画", "2本目の動画"],
            [["質問", "動画添付＋「확인해」", "IMG_0157.MOV＋「이건 어떤지 확인해봐.」"],
             ["読み取り", "「구두 닦는 노인」と推定 — 後半「는 노인」は比較的明瞭、前半は画の重なりで不確実", "「코드 깎는 노인」— 指先の軌跡 코 → 드 → 깎 → 는 → 노 → 인"],
             ["画面表示時間", "3m 11s 処理", "1m 37s 処理"],
             ["モデル表示", "GPT-6.3 Astra Medium", "GPT-6.3 Astra Medium"]]
        ),
        "demo_cap": "<b>1:24</b> ChatGPT Web — 2本目の動画で「코드 깎는 노인」と訂正した応答。画面下部の焼き込み韓国語字幕は切り取っています。",
        "demo_note": "作者はこの機能が「ChatGPT Web、Codexデスクトップ版、APIで使えるように見える」と話しています（1:41〜1:46）。このページでは利用可否を独自に確認していません。",
        "s3_title": "動画が必要な理由：スクリーンショットは静的",
        "s3_p": [
            "バイブコーディングで画面の結果をAIに見せる時、通常はスクリーンショットを撮って貼ります。しかしスクリーンショットは一瞬しか写しません。「押したら要素が一瞬出て消えた」のような<b>時間にまたがる状態変化</b>は説明しにくいのです。",
            "作者はそんな時、症状を動画で録画して渡せば、言葉での説明の代わりに状況そのものを伝えられると言います。下の <code>filebox</code> がその例です。",
        ],
        "s3_rows": [
            ("スクリーンショット", "結果の状態を1つだけ保存。時間の流れ、音、カーソルやキー入力の順序は残らない。"),
            ("画面録画", "出現→消滅の遷移、クリック・ドラッグ・スクロール、キー入力、システム音とナレーションを1本に収める。"),
            ("AIが得るもの", "フレームごとの軌跡とタイムスタンプ — Codexは「00:12〜00:16にフォーカス変更」と区間で原因を指す。"),
        ],
        "s4_title": "ゴーストバグ実演：fileboxのカット＆ペースト",
        "s4_p": [
            "作者が制作中のファイル管理アプリ <code>filebox</code> は、2つのパネルの間でカット＆ペーストしてファイルを移動します。通常は <code>file.mp4</code>（2.1 GB）が反対側へ移動します。",
            "バグはこうです。カット → ペースト直後、移動が完了する前にフォーカスを別の場所へ移すと、<b>元のパネルに薄いゴースト行</b>が残ります。移動は終わっているのに薄い <code>file.mp4</code> が残り、リロードでようやく消えます。",
        ],
        "s4_steps": [
            "左パネルの <code>file.mp4</code> をカット",
            "右パネルにペースト",
            "移動完了前にフォーカスを別の場所へ移す",
            "元パネルに薄い <code>file.mp4</code> が残り、リロードで消える",
        ],
        "s4_mid": "作者はこの操作を <b>CokacRecorder</b> で録画し、マイクで状況を説明します。録画が終わるとファイルは自動でクリップボードに入り、Codexのウィンドウにそのまま貼り付け、モデルを <b>GPT 6.3 Astra</b> にして「확인해」と依頼します。",
        "codex_quote": "ファイル移動中にフォーカスを変更すると、元のパネルにファイルのゴーストが残るバグです。……移動完了後も元パネルに file.mp4 が薄く残っています……リロードするとゴーストが消えます",
        "codex_quote_by": "Codexの応答からの引用（翻訳）· 5:46の画面 · 40秒処理後",
        "s4_res": table(["区間", "Codexが動画から読み取った内容"],
            [["00:00–00:08", "ファイル移動が正常に完了"],
             ["00:12–00:16", "ペースト直後、移動完了前にフォーカスが変更"],
             ["00:16–00:30", "移動完了後も元パネルに file.mp4 が薄く残る"],
             ["00:32", "リロードでゴーストが消える"]]),
        "s4_end": "Codexは正確な原因にはコード確認が必要と述べ、その後作者が修正を依頼し、修正後の動作が正常であることを確認して終わります（5:47〜5:54）。",
        "filebox_cap": "<b>2:40</b> filebox — 左「내 파일 > data > fol」に薄い file.mp4（2.1 GB）のゴースト、右「내 파일 > data2」に移動済みの file.mp4。下部字幕は切り取り、画面上のコールアウトは動画本来のものです。",
        "codex_cap": "<b>5:46</b> Codexデスクトップ — CokacRecorderの録画を GPT-6.3 Astra Medium が40秒で区間ごとに診断。",
        "s5_title": "録画から貼り付けまで：macOS標準 vs CokacRecorder",
        "s5_p": [
            "macOS標準の画面収録は、⌘⇧5でツールバーを出し → 録画ボタン → メニューバーの停止ボタン → デスクトップにできたファイルを右クリック→コピー → AIのチャットに貼り付け、という手順です。",
            "作者が紹介する <b>CokacRecorder（코각 레코더）</b> は、ショートカット <b>⌃⌥⌘R</b> を1回押すだけで開始し、同じキーで終了。終了と同時に録画ファイルを<b>クリップボードへ自動コピー</b>します。ダウンロードしたアプリをアプリケーションフォルダへドラッグすればインストール完了で、メニューバーにアイコンが現れます。",
        ],
        "s5_table": table(["手順", "macOS標準の画面収録", "CokacRecorder"],
            [["開始", "⌘⇧5 → ツールバー → 録画ボタン", "⌃⌥⌘R を1回（メニューバーアイコンのクリックでも可）"],
             ["終了", "メニューバーの停止ボタンをクリック", "同じショートカットをもう1回"],
             ["AIへ渡す", "デスクトップのファイルを右クリック→コピー→チャットへ貼り付け", "終了と同時にクリップボードへ自動コピー → そのまま貼り付け"],
             ["画質設定", "標準機能では設定不可（動画内の説明）", "解像度・フレームレート・コーデックを選択 — 作者は1080p・15fps"],
             ["入力の痕跡", "なし", "マウスのクリック・ドラッグ・右クリック・スクロール表示、キー入力表示、システム音・マイク"],
             ["自動化", "なし", "ログイン時に自動起動、空き容量10GB未満で自動停止"]]
        ),
        "s5_note": "macOS標準の手順と「画質設定不可」は動画内の作者の説明に基づきます。CokacRecorderはmacOSアプリで、動画説明のリンクは <code>kstost.github.io/CokacRecorder/</code> です。",
        "s6_title": "CokacRecorder 設定ツアー（5:56〜8:29）",
        "s6_p": [
            "設定ウィンドウは General・Shortcut・Recording・Storage の4タブ構成です。作者が「重要」と挙げた項目を画面と発言から整理しました。",
        ],
        "s6_tables": [
            ("General · Shortcut", table(["項目", "動画での説明"],
                [["録画後にクリップボードへ自動コピー", "オン/オフ可能 — このアプリの中心的便利機能"],
                 ["メニューバーに録画時間を表示", "録画中の経過時間をメニューバーに出すか選択"],
                 ["ログイン時に自動起動", "Mac起動時に自動で起動するか"],
                 ["ショートカット", "既定は ⌃⌥⌘R、任意の組み合わせに変更可能。他のアプリにフォーカスがあっても動作"],
                 ["入力監視", "Input Monitoring が許可されている表示"]])),
            ("Recording — 作者の推奨設定", table(["項目", "画面に表示された値"],
                [["Resolution", "Up to 1920×1080"],
                 ["Codec", "HEVC (H.265)"],
                 ["Frame rate", "15 fps"],
                 ["Show mouse pointer", "オン"],
                 ["Show mouse and trackpad gestures", "オン — クリックは黄色い円と「클릭」、ドラッグは青い線・ドロップは緑の円、右クリックは黄色、スクロールは紫色と方向表示"],
                 ["Show keystrokes", "オン — Horizontal position 1/20 (Left)、Vertical position 20/20 (Top)、Text size 22 pt"],
                 ["オーディオ", "システム音とマイクを一緒に録音（マイクを入れると説明も収録）"],
                 ["Records / Format", "The display under the mouse pointer / MP4 (HEVC, AAC)"]])),
            ("Storage", table(["項目", "動画での説明"],
                [["保存場所", "指定可能 — 作者はデスクトップを使用"],
                 ["フォルダを開く", "⌃⌥⌘F で保存フォルダをFinderで開く"],
                 ["容量不足で自動停止", "空き容量が10GB未満になると録画を自動停止"]]))],

        "s6_why": "作者の理由：動画はAIに処理させるので<b>大きすぎるファイルは得にならない</b>とし、1080p・15fpsに設定しています。キー入力表示は画面を隠さないよう<b>最上部</b>に置き、AIが画面だけでもどのキーを押したか分かるようにします。クリック・ドラッグ・スクロールの表示もAIの操作把握に役立つといいます。",
        "s6_rec_cap": "<b>6:55</b> Recording タブ — Up to 1920×1080、HEVC (H.265)、15 fps、マウスポインタ・ジェスチャ表示オン。",
        "s6_keys_cap": "<b>7:50</b> Keystrokes — 表示オン、横 1/20 Left、縦 20/20 Top、22 pt。",
        "s6_note": "設定画面の文言は英語UIのまま、説明は作者の発言を翻訳・要約したものです。このページのためにCokacRecorderを実際にインストール・実行して検証はしていません。",
        "s7_title": "動画の分解",
        "s7_p": "制作は画面録画が中心で、冒頭に指で文字を書く実写クリップ、短い3Dタイトルカードが入ります。字幕・黄色いコールアウト・丸囲みは編集時のオーバーレイです。下の数値は rea-video の自動分解結果です。",
        "s7_table": table(["時間", "割合", "分類", "内容"], [
            ["529.1 s", "96.96%", "code / template render", "ピクセル統計ではコード/テンプレートレンダーに分類 — 実際は ChatGPT Web、filebox（Chrome）、Codexデスクトップ、CokacRecorder設定などのUI画面録画が大部分"],
            ["15.23 s", "2.79%", "3D render", "モーションタイトルカード（「녹화. 정지. 붙V」など）— ピクセル統計基準"],
            ["1.37 s", "0.25%", "static hold", "静止画を保持する区間"],
        ]),
        "s7_note": "44ショット、545.7秒、平均12.4秒、信頼度0.674。字幕256行（入場効果：hard in 88 · scale pop 36 · type-on 5 · fade in 3 · slide in 1）、ステッカー5個、カット11・ディゾルブ16・ジャンプ13・ワイプ3。VLM未使用でピクセル統計のみの分類のため信頼度は限定的で、UI画面録画をcode_renderにまとめるため97%を「すべてコード描画」と読むべきではありません。冒頭の手書きクリップは顔なし、手のみです。",
        "s7_ch_title": "ナレーション基準の区間",
        "s7_chapters": [("0:00–1:24", "手書き読み取りデモ", "木に書いた文字をChatGPTに添付 → 「구두 닦는 노인」と誤読 → ゆっくり書き直した動画 → 「코드 깎는 노인」と訂正"),
                         ("1:24–2:23", "ビデオアンダースタンディング紹介", "画面＋音の複合分析、ChatGPT Web・Codexデスクトップ・APIで利用可能との説明"),
                         ("2:23–3:45", "スクショの限界とfilebox", "静止画は時間的状態を伝えられない → fileboxのカット＆ペーストのゴーストバグ紹介"),
                         ("3:45–4:43", "CokacRecorder 紹介・インストール", "⌃⌥⌘Rで開始・終了、終了時にクリップボードへ自動コピー、アプリケーションフォルダへドラッグ"),
                         ("4:43–5:56", "ゴーストバグ録画 → Codex診断 → 修正", "マイク説明付き録画、Codexへ貼り付け、40秒後のタイムスタンプ診断、修正後の正常動作を確認"),
                         ("5:56–8:29", "CokacRecorder 設定", "General・Shortcut・Recording・Storage — 1080p/15fps、マウス・キー入力表示、音声、保存・10GB自動停止"),
                         ("8:29–9:06", "活用と締め", "動画クリップの準備・記録用途、動画理解能力との相乗効果、登録・高評価のお願い")],
        "s7_frames_title": "フレームサンプル",
        "s8_title": "出典・免責",
        "s8_p": [
            "元動画：<a href='https://youtu.be/JeUdBY3GJNM' target='_blank' rel='noopener'>https://youtu.be/JeUdBY3GJNM</a>（비디오언더스탠딩 | 코드깎는 노인、2026.12.17公開、9:06）。",
            "言及されたアプリのリンク：<a href='https://kstost.github.io/CokacRecorder/' target='_blank' rel='noopener'>kstost.github.io/CokacRecorder</a>。モデル・サービス名（GPT 6.3 Astra、GPT-6.3 Astra Medium）は動画の画面と発言どおりの表記です。",
            "本ページは学習目的の非公式な動画分解であり、作者・OpenAIとは無関係です。数値と画面内容は動画内の発言・表示を引用したもので、性能・提供状況・修正の有効性は独自に検証していません。",
            "フレームは元動画から切り出し、下部の焼き込み字幕帯を切り取った引用画像です。元のmp4は本サイトに置かず、権利者の要請があればフレームを削除します。",
        ],
        "transcript_title": "韓国語の原文字幕",
        "transcript_note": "動画の韓国語自動字幕を段落単位で整理した原文です。自動字幕は誤認識があるため本文と照らし合わせて読んでください。",
        "footer_left": "元動画：<a href='https://youtu.be/JeUdBY3GJNM' target='_blank' rel='noopener'>비디오언더스탠딩 | 코드깎는 노인</a><br>動画分解：rea-video · 整理：dogebi",
        "footer_right": "数値は動画内の発言・画面表示の引用で、独自検証はしていません。<br>2026.12.17 · スナップショット",
    },
}

ORDER = ["ko", "en", "zh", "ja"]
DIRS = {"ko": "", "en": "en/", "zh": "zh/", "ja": "ja/"}


def transcript_paras():
    s = (BASE / "transcript.js").read_text(encoding="utf-8")
    paras = re.findall(r'"((?:[^"\\]|\\.)*)"', s)
    return [p.replace("\\\"", '"') for p in paras]


def build_page(code, resp):
    d = CONFIG[code]
    prefix = "" if code == "ko" else "../"
    tparas = transcript_paras()
    tr_html = ''.join(f'<p>{esc(p)}</p>' for p in tparas)
    toc = ''.join(f'<a href="#s{i+1}">{esc(t)}</a>' for i, t in enumerate(d["toc"]))
    kpis = ''.join(f'<div class="kpi"><span class="v">{esc(v)}</span><span class="k">{esc(k)}</span></div>' for v, k in d["kpis"])
    meta = ''.join(f'<dt>{esc(dt)}</dt><dd>{dd}</dd>' for dt, dd in d["meta"])
    s2_rows = d["demo_table"]
    sections = []
    sections.append(f'''<section id="s1">
<p class="kicker">01</p>
<h2>{esc(d["s1_title"])}</h2>
{''.join(f'<p>{p}</p>' for p in d["s1_p"])}
<div class="kpis">{kpis}</div>
<div class="chartwrap">{workflow_svg(d["wf_nodes"], d["wf_aria"])}<p class="chartcap">{esc(d["wf_cap"])}</p></div>
</section>''')

    sections.append(f'''<section id="s2">
<p class="kicker">02</p>
<h2>{esc(d["s2_title"])}</h2>
{''.join(f'<p>{p}</p>' for p in d["s2_p"])}
{s2_rows}
{''.join(f'<p>{p}</p>' for p in ())}
<div class="chartwrap">{readtime_svg(d["read_rows"], d["read_aria"])}<p class="chartcap">{esc(d["read_cap"])}</p></div>
<p class="note">{d["demo_note"]}</p>
<figure><img src="{prefix}assets/frames/chat.jpg" alt="ChatGPT web response at 1:24 — corrected reading '코드 깎는 노인'" width="1920" height="900"><figcaption>{d["demo_cap"]}</figcaption></figure>
</section>''')

    rows_html = ''.join(f'<div><h3>{esc(h)}</h3><p>{p}</p></div>' for h, p in d["s3_rows"])
    sections.append(f'''<section id="s3">
<p class="kicker">03</p>
<h2>{esc(d["s3_title"])}</h2>
{''.join(f'<p>{p}</p>' for p in d["s3_p"])}
<div class="rows">{rows_html}</div>
<figure><img src="{prefix}assets/frames/filebox.jpg" alt="filebox app showing dim file.mp4 ghost row" width="1920" height="900"><figcaption>{d["filebox_cap"]}</figcaption></figure>
</section>''')

    steps = ''.join(f'<li>{x}</li>' for x in d["s4_steps"])
    sections.append(f'''<section id="s4">
<p class="kicker">04</p>
<h2>{esc(d["s4_title"])}</h2>
{''.join(f'<p>{p}</p>' for p in d["s4_p"])}
<ol class="clean">{steps}</ol>
<p>{d["s4_mid"]}</p>
<blockquote class="big-quote">{esc(d["codex_quote"])}<footer>{esc(d["codex_quote_by"])}</footer></blockquote>
{d["s4_res"]}
<p>{d["s4_end"]}</p>
<figure><img src="{prefix}assets/frames/codex.jpg" alt="Codex desktop timestamped video diagnosis" width="1920" height="900"><figcaption>{d["codex_cap"]}</figcaption></figure>
</section>''')

    s5_rows = ''
    findings = {
        "ko": ("왼쪽 패널 file.mp4 잘라내기 → 오른쪽 패널에 붙여넣기 → 이동 완료 전에 포커스 이동", "마이크로 ‘지금 파일 하나 있고…’ 설명하면서 녹화", "40초 뒤 00:00–00:32 구간별 진단 → 고쳐 달라고 요청 → 정상 동작 확인"),
        "en": ("Cut file.mp4 in the left panel → paste into the right panel → move focus before the move completes", "Records while explaining through the microphone", "40 s later: 00:00–00:32 breakdown → asks for a fix → verifies it works"),
        "zh": ("左侧剪切 file.mp4 → 粘贴到右侧 → 移动完成前切换焦点", "边用麦克风讲解边录制", "40 秒后按 00:00–00:32 分段诊断 → 请求修复 → 确认正常工作"),
        "ja": ("左パネルで file.mp4 をカット → 右パネルへ貼り付け → 移動完了前にフォーカス移動", "マイクで説明しながら録画", "40秒後に 00:00–00:32 の区間診断 → 修正を依頼 → 正常動作を確認"),
    }[code]
    sections.append(f'''<section id="s5">
<p class="kicker">05</p>
<h2>{esc(d["s5_title"])}</h2>
{''.join(f'<p>{p}</p>' for p in d["s5_p"])}
{d["s5_table"]}
<p class="note">{d["s5_note"]}</p>
<div class="rows">
<div><h3>1</h3><p>{esc(findings[0])}</p></div>
<div><h3>2</h3><p>{esc(findings[1])}</p></div>
<div><h3>3</h3><p>{esc(findings[2])}</p></div>
</div>
</section>''')

    settings_html = ''
    for title, tbl in d["s6_tables"]:
        settings_html += f'<h3>{esc(title)}</h3>{tbl}'
    sections.append(f'''<section id="s6">
<p class="kicker">06</p>
<h2>{esc(d["s6_title"])}</h2>
{''.join(f'<p>{p}</p>' for p in d["s6_p"])}
{settings_html}
<p>{d["s6_why"]}</p>
<figure><img src="{prefix}assets/frames/settings-rec.jpg" alt="CokacRecorder Recording settings: 1080p, HEVC, 15 fps" width="1920" height="900"><figcaption>{d["s6_rec_cap"]}</figcaption></figure>
<figure><img src="{prefix}assets/frames/settings-keys.jpg" alt="CokacRecorder Keystrokes settings: top position, 22 pt" width="1920" height="900"><figcaption>{d["s6_keys_cap"]}</figcaption></figure>
<p class="note">{d["s6_note"]}</p>
</section>''')

    chapters = tl(d["s7_chapters"])
    sections.append(f'''<section id="s7">
<p class="kicker">07</p>
<h2>{esc(d["s7_title"])}</h2>
<p>{esc(d["s7_p"])}</p>
{d["s7_table"]}
<p class="small">{esc(d["s7_note"])}</p>
<h3>{esc(d["s7_ch_title"])}</h3>
{chapters}
</section>''')

    links = ''.join(f'<p>{p}</p>' for p in d["s8_p"])
    sections.append(f'''<section id="s8">
<p class="kicker">08</p>
<h2>{esc(d["s8_title"])}</h2>
{links}
<h3>{esc(d["transcript_title"])}</h3>
<p class="small">{esc(d["transcript_note"])}</p>
<details class="script"><summary>{esc(d["transcript_title"])}</summary><div id="scriptBody">{tr_html}</div></details>
</section>''')

    body = f'''<div class="topbar"><div class="wrap">
  <span>{esc(d["topbar"])}</span>
  <span class="right">
    <span class="langs">
      <a class="{'on' if code=='ko' else ''}" href="{prefix}">KO</a>
      <a class="{'on' if code=='en' else ''}" href="{prefix}en/">EN</a>
      <a class="{'on' if code=='zh' else ''}" href="{prefix}zh/">中文</a>
      <a class="{'on' if code=='ja' else ''}" href="{prefix}ja/">日本語</a>
    </span>
    <button class="themebtn" type="button" data-theme-toggle aria-label="Toggle dark mode"><span class="moon" aria-hidden="true"></span><span class="sun" aria-hidden="true"></span></button>
  </span>
</div></div>

<header class="wrap">
  <div class="hero">
    <div class="hero-copy">
      <p class="kicker">{esc(d["kicker"])}</p>
      <h1>{d["h1"]}</h1>
      <p class="lede">{d["lede"]}</p>
    </div>
    <dl class="hero-meta">{meta}</dl>
  </div>
</header>

<div class="wrap">
<div class="shell">
<aside class="toc" aria-label="Contents">
  <div class="toc-title">{'목차' if code=='ko' else ('Contents' if code=='en' else ('目录' if code=='zh' else '目次'))}</div>
  {toc}
</aside>
<main>
{''.join(sections)}
</main>
</div>
</div>

<footer><div class="wrap">
  <div>{d["footer_left"]}</div>
  <div>{d["footer_right"]}</div>
</div></footer>
<script>window.LANG='{code}';</script>
<script src="{prefix}assets/theme.js" defer></script>
</body>
</html>
'''
    head = page_head(d["lang"], "#ebf0ed", "#111b22")
    head = head.replace("__CSS__", f"{prefix}styles.css").replace("{TITLE}", esc(d["title"])).replace("{DESC}", esc(d["desc"]))
    return head + body


def main():
    for code in ORDER:
        out = BASE / DIRS[code] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build_page(code, None), encoding="utf-8")
        print("wrote", out)


if __name__ == "__main__":
    main()
