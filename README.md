# ЙЦУКЕН 마스터 (Russian Keyboard Trainer)

물리 **QWERTY** 키보드에 스티커를 붙이지 않고 표준 러시아어(**ЙЦУКЕН**) 키보드 배열을 머슬 메모리로 암기하기 위한 정적 웹 앱입니다. 외부 CDN이나 빌드 도구 없이 브라우저에서 바로 실행됩니다.

## 주요 기능

- **1,624개 실전 러시아어 단어장 + 30개 실전 문장** (ТРКИ A1 798 · A2 615 · B1 211):
  - 단일 마스터 데이터([`data/words.js`](data/words.js), [`data/words.json`](data/words.json))에서 각 단어의 글자를 자동 분석해 1~5단계 해금 위치를 자동 분류합니다.
  - 12개 테마 단어장(인사·동사·형용사·음식·여행·사람·집·자연·시간·직장/IT·문화·문법) + 난이도(A1/A2/B1/TOP 300) · 품사 필터 제공
- **스마트 출제 & 강세(ударение) 표시**:
  - `안 쳐본 단어 우선` / `오타 복습 우선` / `무작위` 출제 지원 및 단어별 경험 기록(`localStorage`) 추적
  - `강세 표시` 토글로 화면에 `доро́га`처럼 강세를 표시하면서 입력은 일반 `дорога`로 판정
- **내 단어장 가져오기 (CSV · TSV · Anki)**:
  - 앱 내 `내 단어장` 탭에서 Anki 내보내기(`.txt`/`.tsv`), CSV, 엑셀 붙여넣기 및 파일 업로드 지원
  - 한글 발음 가이드가 비어 있으면 자동으로 생성되며, 저장된 단어장은 `테마 단어장`에서 바로 연습하거나 TSV로 내보낼 수 있습니다.
- **물리 키(`KeyboardEvent.code`) 시뮬레이션 & 4단계 암기 가림막**:
  - OS 입력기가 한글·영어 상태여도 바로 표준 ЙЦУКЕН 입력을 시뮬레이션 (`OS 러시아어 입력기` 전환 모드 포함)
  - `입문(둘 다)` → `적응(키릴만)` → `고스트(마스터 키 자동 숨김)` → `블라인드(오타·멈춤 시 힌트)`
  - 키별 정확도·반응 속도 히트맵, 취약 키 집중 훈련, 러시아어 TTS(`ru-RU`), 자유 입력(디지털 스티커), 라이트/다크 테마 지원

## 실행 방법

1. 저장소를 내려받아 `index.html`을 브라우저로 바로 열거나,
2. **GitHub Pages** (`Settings → Pages → Deploy from a branch → main / (root)`)를 활성화해 웹에서 바로 사용하세요.

## 단어장 대량 확장 파이프라인 (`scripts/build_words.py`)

파이썬 표준 라이브러리만 사용하며, [`data/sources/`](data/sources/)의 TSV 원본을 검증·병합해 `data/words.js`와 `data/words.json`을 생성합니다.

```bash
# 기본 소스(data/sources/*.tsv + data/sentences.tsv) 빌드 및 검증
python3 scripts/build_words.py

# 개인 TSV 단어장 추가 병합
python3 scripts/build_words.py --add-tsv my_words.tsv

# 오픈 Wiktionary 덤프(kaikki.org Russian JSONL)에서 초반 단계(1~2단계) 단어 추가 추출
python3 scripts/build_words.py --kaikki kaikki.org-dictionary-Russian.jsonl --kaikki-stages 1,2 --kaikki-limit 500
```

TSV 컬럼 형식 (`\t` 구분):
```tsv
ru	stress	ko	pron	pos	level	tags
дорога	доро́га	길 / 도로	다로가	명사	A1	travel
```
(`pron`을 비워두면 러시아어 강세 기반 한글 발음 가이드가 자동 생성됩니다.)
