# Regulatory Guideline Automation

**식약처, PMDA, FDA, EMA 규제 가이드라인 자동 수집, 분류, 번역**

연간 **390시간 절감** (주 8.75시간 → 1.25시간)

---

## 🚀 빠른 시작

### 1. 설치

```bash
cd .claude/skills/regulatory-collector
pip install -r requirements.txt
```

### 2. API 키 설정

```bash
python scripts/setup_api_keys.py
```

Claude API 키를 입력하면 자동으로 설정 완료됩니다.

### 3. 실행

```bash
# FDA 가이드라인 수집 (테스트)
python scripts/collect_guidelines.py --agency fda --max-results 10

# 모든 기관에서 수집
python scripts/collect_guidelines.py --all
```

---

## 📋 기능

### Phase 1 (MVP)
- ✅ FDA, EMA, PMDA, MFDS 4개 기관 자동 수집
- ✅ AI 기반 자동 분류 (5개 카테고리)
- ✅ 요약 한국어 번역
- ✅ Excel 파일 출력

### Phase 2 (Week 3)
- ⏳ Notion 데이터베이스 자동 업데이트
- ⏳ Gmail 결과 이메일 발송
- ⏳ PDF 보고서 생성

### Phase 3 (선택)
- ⏳ 자동 스케줄링 (주 2회)
- ⏳ 웹 대시보드

---

## 📚 자세한 내용

자세한 사용법과 설정 옵션은 [SKILL.md](SKILL.md)를 참조하세요.

---

## 🔧 문제 해결

**Python이 설치되지 않은 경우:**
```bash
# Mac에서 Homebrew로 설치
brew install python
```

**패키지 설치 오류:**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**API 키 오류:**
- [Anthropic Console](https://console.anthropic.com/)에서 API 키 확인
- `.claude/skills/regulatory-collector/config/.env` 파일 확인

---

## 📊 출력 파일

모든 결과는 프로젝트 루트의 `outputs/` 디렉토리에 저장됩니다:

```
outputs/
├── excel/regulatory_guidelines_20260117.xlsx  # Excel 파일
├── pdf/regulatory_report_20260117.pdf         # PDF 보고서
├── data/20260117_100000/                      # 원본 JSON 데이터
└── logs/collection_20260117_100000.log        # 실행 로그
```

---

**🤖 Claude Code로 자동화하세요!**
