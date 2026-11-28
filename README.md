# klms-lecture-transcript

Claude Code skill: KAIST KLMS(Panopto) 수업 영상을 로그인된 Chrome 세션으로 다운로드 →
Whisper로 한국어 스크립트 추출 → 강의 핵심정리. **macOS · Windows 공용.**

## 사용 요구사항

| 항목 | 내용 |
|---|---|
| Claude | **내 컴퓨터에서 실행되는 Claude Code** — 터미널 CLI, Claude 데스크톱 앱의 **Code 탭**(실행 위치: Local), VS Code·JetBrains 확장 중 아무거나 |
| 브라우저 | Chrome + [Claude in Chrome](https://claude.com/chrome) 확장, KLMS에 로그인된 상태 |
| Python | 3.10 이상 (macOS: python.org 설치본 또는 `brew install python` / Windows: `winget install Python.Python.3.12`) |
| OS | macOS(Apple Silicon·Intel) 또는 Windows |
| 저장공간 | 1시간 영상당 약 300~450MB + Whisper 모델 약 1.5GB(최초 1회) |
| 기타 | ffmpeg는 자동 설치(imageio-ffmpeg). git이 없으면 GitHub에서 ZIP으로 받아 스킬 폴더에 풀어도 됨 |

**사용할 수 없는 곳**
- claude.ai 웹 채팅·모바일 앱, 데스크톱 앱의 일반 채팅 탭 — 클라우드에서 실행되어 내 Chrome의 KLMS 로그인과 로컬 파일에 접근할 수 없음
- 클라우드 실행 Claude Code(claude.ai/code, 데스크톱 Code 탭의 클라우드 환경) — 같은 이유

**Claude 없이 전사만 하기:** 영상을 직접 받아둔 경우(Panopto에 다운로드 버튼이 켜져 있을 때)
`setup.py` 실행 후 `<venv python> scripts/transcribe.py <출력폴더> <영상.mp4>`로 텍스트만 뽑을 수 있다.

## 설치

macOS
```bash
git clone https://github.com/chonglee9142/klms-lecture-transcript ~/.claude/skills/klms-lecture-transcript
python3 ~/.claude/skills/klms-lecture-transcript/scripts/setup.py
```

Windows (PowerShell)
```powershell
git clone https://github.com/chonglee9142/klms-lecture-transcript "$env:USERPROFILE\.claude\skills\klms-lecture-transcript"
py "$env:USERPROFILE\.claude\skills\klms-lecture-transcript\scripts\setup.py"
```

| 환경 | 전사 엔진 | 속도(1시간 영상) |
|---|---|---|
| Apple Silicon Mac | mlx-whisper (GPU) | 약 2분 |
| Windows + NVIDIA GPU | faster-whisper (CUDA) | 수 분 |
| Windows / Intel Mac (CPU) | faster-whisper (CPU) | 수십 분 |

설치 후 마지막 줄에 출력되는 경로가 전사용 python이다
(macOS `~/.klms-transcript-venv/bin/python`, Windows `%USERPROFILE%\.klms-transcript-venv\Scripts\python.exe`).

## 사용

Claude Code(CLI 또는 데스크톱 앱 Code 탭)에서: `<KLMS LTI 링크> 11/21 수업영상 다운받아서 강의내용 핵심정리해줘`
