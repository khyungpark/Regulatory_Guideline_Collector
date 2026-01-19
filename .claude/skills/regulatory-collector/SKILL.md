# Regulatory Guideline Collector

**식약처, PMDA, FDA, EMA 규제 가이드라인을 자동으로 수집, 분류, 번역하는 자동화 시스템**

---

## 📋 개요

이 스킬은 다음 4개 규제 기관의 가이드라인을 자동으로 수집합니다:

- 🇰🇷 **MFDS** (식약처) - 대한민국
- 🇯🇵 **PMDA** - 일본
- 🇺🇸 **FDA** - 미국
- 🇪🇺 **EMA** - 유럽

### 주요 기능

1. **자동 검색 및 수집**: 설정된 키워드로 4개 기관 웹사이트 자동 검색
2. **AI 기반 분류**: Claude API를 활용한 자동 카테고리 분류
3. **요약 번역**: 영어/일본어 → 한국어 자동 번역
4. **다양한 출력**: Excel, PDF, JSON 형식 지원
5. **외부 연동**: Notion, Gmail 자동 연동 (Phase 2)

### 시간 절감 효과

- **현재**: 주 2-3회 × 3.5시간 = 주 8.75시간
- **자동화 후**: 주 2-3회 × 0.5시간 = 주 1.25시간
- **절감**: 주 7.5시간 = **연간 390시간** (약 49일)

---

## 🔧 사전 요구사항

### 필수 소프트웨어

```bash
# Python 3.8 이상
python --version

# pip (Python 패키지 관리자)
pip --version
```

### Python 패키지 설치

```bash
cd .claude/skills/regulatory-collector
pip install -r requirements.txt
```

### API 키

**필수:**
- [Anthropic Claude API](https://console.anthropic.com/) 키

**선택 (Phase 2):**
- Notion API 키
- Gmail API 자격증명

---

## 🚀 워크플로우

### 1단계: 첫 실행 설정

```bash
# API 키 설정 (대화형)
python scripts/setup_api_keys.py
```

프롬프트에 따라 Claude API 키를 입력하면 `.env` 파일이 자동 생성됩니다.

### 2단계: 테스트 실행

```bash
# FDA에서 10개 가이드라인 수집 (테스트)
python scripts/collect_guidelines.py --agency fda --max-results 10
```

**예상 출력:**
```
🔍 Collecting from FDA...
████████████████████ 10 collected

🤖 Classifying...     ████████████████████ 10/10
🌐 Translating...     ████████████████████ 10/10
📊 Exporting Excel... ✓ outputs/excel/regulatory_guidelines_20260117.xlsx

✅ Complete! (2 min 34 sec)
```

### 3단계: 전체 수집

```bash
# 모든 기관에서 수집
python scripts/collect_guidelines.py --all

# 특정 기관만 선택
python scripts/collect_guidelines.py --agency fda --agency ema

# 커스텀 키워드
python scripts/collect_guidelines.py --all --keywords "CAR-T,stem cell,CRISPR"
```

---

## 📊 스크립트 옵션

### collect_guidelines.py

```bash
python scripts/collect_guidelines.py [옵션]
```

**주요 옵션:**

| 옵션 | 설명 | 예시 |
|------|------|------|
| `--all` | 모든 기관 수집 | `--all` |
| `--agency` | 특정 기관 지정 | `--agency fda` |
| `--max-results` | 최대 수집 개수 | `--max-results 50` |
| `--keywords` | 커스텀 키워드 | `--keywords "CAR-T,gene therapy"` |
| `--output-dir` | 출력 디렉토리 | `--output-dir /path/to/outputs` |
| `--skip-existing` | 중복 건너뛰기 | `--skip-existing` |
| `--export-notion` | Notion 연동 (Phase 2) | `--export-notion` |
| `--email` | 이메일 발송 (Phase 2) | `--email` |

**예시:**

```bash
# FDA와 EMA에서 각 20개씩 수집
python scripts/collect_guidelines.py --agency fda --agency ema --max-results 20

# 모든 기관에서 수집 후 Notion에 저장 및 이메일 발송 (Phase 2)
python scripts/collect_guidelines.py --all --export-notion --email

# 커스텀 키워드로 수집
python scripts/collect_guidelines.py --all --keywords "CAR-T therapy,chimeric antigen receptor"
```

---

## 📁 데이터 구조

### 수집된 원본 데이터 (JSON)

```json
{
  "agency": "FDA",
  "title": "Chemistry, Manufacturing, and Control (CMC) Information for Human Gene Therapy...",
  "url": "https://www.fda.gov/...",
  "published_date": "2020-01-01",
  "summary": "This guidance provides recommendations...",
  "collected_at": "2026-01-17T10:00:00Z"
}
```

### 분류 후 데이터

```json
{
  ...기존 필드...,
  "category": "cmc_quality",
  "category_name": "품질관리 (CMC)",
  "confidence": 0.95,
  "reasoning": "제조 및 품질관리 관련 내용"
}
```

### 번역 후 데이터

```json
{
  ...기존 필드...,
  "title_kr": "인간 유전자 치료제를 위한 화학, 제조 및 관리(CMC) 정보...",
  "summary_kr": "이 가이드는 다음에 대한 권장사항을 제공합니다..."
}
```

### Excel 출력 구조

**Sheet 1: Summary**
- 총 수집 개수
- 기관별 통계
- 카테고리별 통계
- 수집 일시

**Sheet 2: Guidelines**

| 열 이름 | 설명 |
|---------|------|
| Agency | 규제 기관 (FDA/EMA/PMDA/MFDS) |
| Title | 원문 제목 |
| Title (KR) | 한글 번역 제목 |
| Category | 분류 카테고리 |
| Confidence | AI 분류 신뢰도 (0-1) |
| Published Date | 발행일 |
| URL | 원문 링크 |
| Summary | 원문 요약 |
| Summary (KR) | 한글 번역 요약 |
| Collected At | 수집 일시 |

---

## ⚙️ 설정 파일

### config/keywords.yaml

검색 키워드를 커스터마이징할 수 있습니다:

```yaml
base_keywords:
  - "cell therapy"
  - "gene therapy"
  - "ATMP"
  - "CGT"
  - "advanced therapy"

additional_keywords:
  - "CAR-T"
  - "stem cell"
  # 원하는 키워드 추가

exclude_keywords:
  - "draft"
  - "withdrawn"
```

### config/categories.yaml

분류 카테고리를 커스터마이징할 수 있습니다:

```yaml
categories:
  - id: clinical_trials
    name: "임상시험 관련"
    keywords:
      - "clinical trial"
      - "phase 1"
      # ...
```

### config/.env

API 키 및 환경 변수:

```bash
ANTHROPIC_API_KEY=sk-ant-api...
DEFAULT_MAX_RESULTS=50
HEADLESS_BROWSER=true
LOG_LEVEL=INFO
```

---

## 🔍 에러 처리

### 일반적인 에러 및 해결 방법

#### 1. API 키 오류

```
Error: Invalid API key
```

**해결:**
```bash
# API 키 재설정
python scripts/setup_api_keys.py

# 또는 .env 파일 직접 수정
vi .claude/skills/regulatory-collector/config/.env
```

#### 2. 웹 스크래핑 실패

```
Error: Timeout while loading page
```

**해결:**
- 인터넷 연결 확인
- VPN 사용 시 비활성화 테스트
- `--headless false` 옵션으로 브라우저 표시해서 디버깅

#### 3. 패키지 설치 오류

```
Error: No module named 'selenium'
```

**해결:**
```bash
pip install -r requirements.txt --upgrade
```

#### 4. AI 분류 실패

```
Error: Rate limit exceeded
```

**해결:**
- 잠시 대기 후 재시도 (API 자동 재시도 로직 포함)
- `--max-results` 값을 줄여서 실행

---

## 📈 출력 예시

### 터미널 출력

```
🔍 규제 가이드라인 수집 시작...

[1/4] FDA 수집 중...
  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ 100% (25/25)
  ✓ 25개 수집 완료

[2/4] EMA 수집 중...
  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ 100% (22/22)
  ✓ 22개 수집 완료

[3/4] PMDA 수집 중...
  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ 100% (20/20)
  ✓ 20개 수집 완료

[4/4] MFDS 수집 중...
  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ 100% (18/18)
  ✓ 18개 수집 완료

🤖 AI 분류 중...
  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ 100% (85/85)

🌐 번역 중...
  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ 100% (85/85)

📊 Excel 생성...
  ✓ outputs/excel/regulatory_guidelines_20260117.xlsx

✅ 수집 완료!

📊 요약:
  - 총 수집: 85개
  - 신규: 23개
  - 업데이트: 4개
  - 중복: 58개

📁 카테고리별:
  - 임상시험: 30개
  - CMC/품질: 25개
  - 안전성/유효성: 15개
  - 비임상: 10개
  - 기타: 5개

⏱ 소요 시간: 8분 12초

👉 다음 단계:
  1. Excel 파일 확인: outputs/excel/regulatory_guidelines_20260117.xlsx
  2. 원본 데이터: outputs/data/20260117_100000/
```

---

## 🔐 보안

### API 키 관리

- API 키는 `.env` 파일에 저장 (gitignored)
- 절대 GitHub에 커밋하지 않음
- `setup_api_keys.py`를 사용하여 안전하게 설정

### 데이터 프라이버시

- 수집 데이터는 공개 가이드라인 문서
- 개인정보 미포함
- 로컬 저장 (Notion/Gmail 연동은 선택)

---

## 🛠 고급 사용법

### 배치 스크립트 생성

주기적 실행을 위한 셸 스크립트:

```bash
#!/bin/bash
# weekly_collection.sh

cd /Users/parkkyu-hyung/Downloads/gpters-20th-duwls-templates-main/.claude/skills/regulatory-collector
python scripts/collect_guidelines.py --all --export-notion --email

echo "Collection completed at $(date)"
```

### macOS launchd 스케줄링 (선택)

```xml
<!-- ~/Library/LaunchAgents/com.regulatory-collector.plist -->
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.regulatory-collector</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/local/bin/python3</string>
        <string>/path/to/collect_guidelines.py</string>
        <string>--all</string>
    </array>
    <key>StartCalendarInterval</key>
    <array>
        <dict>
            <key>Weekday</key>
            <integer>1</integer>  <!-- 월요일 -->
            <key>Hour</key>
            <integer>9</integer>
            <key>Minute</key>
            <integer>0</integer>
        </dict>
        <dict>
            <key>Weekday</key>
            <integer>4</integer>  <!-- 목요일 -->
            <key>Hour</key>
            <integer>9</integer>
            <key>Minute</key>
            <integer>0</integer>
        </dict>
    </array>
</dict>
</plist>
```

---

## 📚 참고 자료

### 규제 기관 링크

- [FDA Guidance Documents](https://www.fda.gov/regulatory-information/search-fda-guidance-documents)
- [EMA Guidelines](https://www.ema.europa.eu/en/human-regulatory-overview/advanced-therapy-medicinal-products-overview)
- [PMDA English Site](https://www.pmda.go.jp/english/)
- [MFDS English Site](https://www.mfds.go.kr/eng/index.do)

### API 문서

- [Anthropic Claude API](https://docs.anthropic.com/claude/reference/getting-started-with-the-api)
- [Notion API](https://developers.notion.com/)
- [Gmail API](https://developers.google.com/gmail/api/guides)

---

## 🤝 지원

문제가 발생하거나 질문이 있으면:

1. [SKILL.md](SKILL.md) 에러 처리 섹션 확인
2. [README.md](README.md) 문제 해결 섹션 확인
3. Claude에게 질문: "regulatory-collector 실행 오류 해결"

---

**🎯 목표 달성: 연간 390시간 절감으로 더 많은 연구 시간 확보!**
