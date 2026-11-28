# klms-lecture-transcript

Claude Code skill: KAIST KLMS(Panopto) 수업 영상을 로그인된 Chrome 세션으로 다운로드 →
mlx-whisper로 한국어 스크립트 추출 → 강의 핵심정리.

## 설치

```bash
git clone https://github.com/chonglee9142/klms-lecture-transcript ~/.claude/skills/klms-lecture-transcript
bash ~/.claude/skills/klms-lecture-transcript/scripts/setup.sh
```

요구사항: Apple Silicon Mac, Homebrew(/opt/homebrew), Claude in Chrome 확장, KLMS 로그인.

## 사용

Claude Code에서: `<KLMS LTI 링크> 11/21 수업영상 다운받아서 강의내용 핵심정리해줘`
