---
name: klms-lecture-transcript
description: KAIST KLMS(Panopto) 수업 영상을 사용자의 로그인된 Chrome 세션으로 다운로드하고, Whisper로 한국어 스크립트를 추출한 뒤 강의 핵심정리를 만든다 (macOS·Windows 공용). "klms 수업영상 정리", "강의 스크립트 추출", klms.kaist.ac.kr/mod/lti 링크 + 날짜가 주어질 때 사용.
---

# KLMS 수업영상 → 스크립트 → 핵심정리

KAIST KLMS의 Panopto 강의 폴더(`klms.kaist.ac.kr/mod/lti/view.php?id=...`)에서 특정 날짜 수업 영상을 받아
한국어로 받아쓰기(전사)하고 핵심을 정리한다.

입력: KLMS LTI 링크 + 수업 날짜(예: 11/21). 날짜가 없으면 물어본다.

`SKILL_DIR` = 이 SKILL.md가 있는 폴더 (보통 `~/.claude/skills/klms-lecture-transcript`,
Windows는 `%USERPROFILE%\.claude\skills\klms-lecture-transcript`).

## 0. 준비 (최초 1회, 이후엔 즉시 통과)

| OS | 명령 |
|---|---|
| macOS | `python3 -I "$SKILL_DIR/scripts/setup.py"` |
| Windows | `py -I "%SKILL_DIR%\scripts\setup.py"` (PowerShell: `py -I "$env:USERPROFILE\.claude\skills\klms-lecture-transcript\scripts\setup.py"`) |

- 마지막 줄에 출력되는 경로가 `VPY`(전사용 python)다.
  macOS: `~/.klms-transcript-venv/bin/python` / Windows: `%USERPROFILE%\.klms-transcript-venv\Scripts\python.exe`
- 엔진은 자동 선택된다: **Apple Silicon Mac → mlx-whisper**(GPU, 1시간 영상 ≈ 2분),
  **Windows·Intel Mac → faster-whisper**(NVIDIA GPU 있으면 CUDA로 빠름, 없으면 CPU라 1시간 영상에 수십 분).
- ffmpeg는 `imageio-ffmpeg`로 같이 깔리므로 따로 설치할 필요 없다.
- Python이 없으면: macOS는 python.org 설치본 또는 `brew install python`, Windows는 `winget install Python.Python.3.12`.
- macOS에서 셸이 Rosetta(x86_64)로 돌 수 있다. setup.py는 이를 감지해 `arch -arm64`로 설치하고,
  전사 실행 때도 `arch -arm64 "$VPY" ...`로 실행해야 한다.

## 1. Panopto 폴더 열기 (Claude in Chrome)

1. `claude-in-chrome` 스킬 규칙대로 tabs_context → 새 탭에서 LTI 링크로 이동.
   KLMS 로그인이 풀려 있으면 사용자에게 로그인을 부탁한다 (비밀번호 입력은 직접 하지 않음).
2. 임베드된 Panopto 목록이 뜨면 폴더 우측 "새 창에서 열기"(↗) 아이콘을 클릭 → `kaist.ap.panopto.com` 탭이 새로 열린다.
   이후 작업은 이 Panopto 탭에서 한다 (같은 오리진이라 fetch가 쿠키를 탄다).

## 2. 해당 날짜 세션 찾기

수업은 보통 `20261121 - 1`, `-2`, `-3` 또는 `2026-11-07 (1)`처럼 여러 파트로 나뉜다. 날짜 표기를 둘 다 시도:

```js
[...document.querySelectorAll('a[href*="Viewer.aspx"]')]
  .map(a=>({t:a.textContent.trim(), id:(a.href.match(/id=([0-9a-f-]{36})/)||[])[1]}))
  .filter(x=>/20261121|2026-11-21/.test(x.t))
```

목록이 25개씩 페이지네이션되므로 없으면 다음 페이지도 확인한다.

## 3. 다운로드 URL 받기 & 자막 확인

```js
const ids = {1:"<id1>", 2:"<id2>"};   // 파트번호: deliveryId
const out = {};
for (const [k,id] of Object.entries(ids)) {
  const body = new URLSearchParams({deliveryId:id, responseType:'json', isEmbed:'false',
    isKollectiveAgentInstalled:'false', invocationId:'', isActiveBroadcast:'false', refreshAuthCookie:'true'});
  const j = await fetch('/Panopto/Pages/Viewer/DeliveryInfo.aspx',{method:'POST',body,credentials:'include'}).then(r=>r.json());
  window['__d'+k] = j;
  out[k] = {dur:j.Delivery?.Duration, podcast:(j.Delivery?.PodcastStreams||[]).length, err:j.ErrorMessage};
}
out
```

Panopto 자동자막(`/Panopto/Pages/Transcription/GenerateSRT.ashx?id=<id>&language=0`)은
한국어 강의를 영어로 인식해 쓸모없는 경우가 많다. 한글 문장이 제대로 나오는지만 짧게 확인하고, 아니면 4단계로 간다.

## 4. 영상 다운로드 (브라우저 → 다운로드 폴더)

URL의 쿼리스트링은 도구 출력에서 가려지므로 셸로 curl하지 말고 브라우저에서 blob으로 저장한다.
사용자가 "다운받아서"라고 요청했으면 그게 다운로드 승인이다; 아니면 파일명·크기를 말하고 먼저 묻는다.

```js
window.__dl = {};
for (const k of [1,2,3]) (async()=>{ try {
  const u = window['__d'+k].Delivery.PodcastStreams[0].StreamUrl;
  const b = await fetch(u,{credentials:'include'}).then(r=>r.blob());
  window.__dl[k] = b.size;
  const a = document.createElement('a'); a.href = URL.createObjectURL(b);
  a.download = `<과목>_<YYYYMMDD>-${k}.mp4`; document.body.appendChild(a); a.click();
} catch(e){ window.__dl[k] = 'ERR '+e } })();
'started'
```

`window.__dl`을 다시 조회해 크기가 다 찼는지 확인하고, 다운로드 폴더(macOS `~/Downloads`,
Windows `%USERPROFILE%\Downloads`)에 파일이 생겼는지 확인한다. (1시간 영상 ≈ 300~450MB)
Chrome이 "여러 파일 다운로드 허용"을 물으면 사용자에게 허용을 부탁한다.

## 5. 전사 (백그라운드)

`run_in_background: true`로 돌린다. 이미 있는 결과 파일은 건너뛰므로 중단돼도 다시 돌리면 된다.

macOS:
```bash
arch -arm64 ~/.klms-transcript-venv/bin/python -I "$SKILL_DIR/scripts/transcribe.py" \
  ~/Downloads/<과목>_<YYYYMMDD>_transcript ~/Downloads/<과목>_<YYYYMMDD>-*.mp4
```
(Intel Mac은 `arch -arm64` 없이)

Windows (PowerShell):
```powershell
& "$env:USERPROFILE\.klms-transcript-venv\Scripts\python.exe" -I "$env:USERPROFILE\.claude\skills\klms-lecture-transcript\scripts\transcribe.py" `
  "$env:USERPROFILE\Downloads\<과목>_<YYYYMMDD>_transcript" (Get-ChildItem "$env:USERPROFILE\Downloads\<과목>_<YYYYMMDD>-*.mp4").FullName
```

결과: `<출력폴더>/<파일명>.txt` (`[HH:MM:SS] 문장` 형식, UTF-8).
CPU 전용 Windows에서 너무 느리면 `WHISPER_MODEL=small`(정확도↓ 속도↑)로 바꿀 수 있다고 사용자에게 알려준다.

## 6. 핵심정리

- 전사문 전체를 읽고(길면 offset으로 나눠 끝까지) 파트별로 정리: 주제 / 핵심 개념·프레임워크 / 사례 / 교수 강조 포인트(과제·시험·다음 주 예고) / 수업 외 에피소드는 짧게.
- Whisper 오인식(고유명사·영어 용어)은 문맥으로 바로잡고, 확실치 않으면 "(인식 불확실)"로 표시.
- 쉬는 시간·영상 시청처럼 말이 없는 구간은 건너뛴다.
- 정리는 기본적으로 채팅에 바로 쓴다. 사용자가 문서·파일로 원하면 그 형식으로 만든다.
- 전사 원문 폴더 경로도 함께 알려준다.

## 정리

작업 후 만든 Chrome 탭을 닫는다. 다운로드한 mp4와 전사 파일은 사용자 파일이므로 지우지 않는다.
