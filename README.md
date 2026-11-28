# klms-lecture-transcript

Claude Code skill: KAIST KLMS(Panopto) 수업 영상을 로그인된 Chrome 세션으로 다운로드 →
Whisper로 한국어 스크립트 추출 → 강의 핵심정리. **macOS · Windows 공용.**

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

요구사항: Python 3.10+, Claude in Chrome 확장, KLMS 로그인. ffmpeg는 자동 설치(imageio-ffmpeg).

## 사용

Claude Code에서: `<KLMS LTI 링크> 11/21 수업영상 다운받아서 강의내용 핵심정리해줘`
