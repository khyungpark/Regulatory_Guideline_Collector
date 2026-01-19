# 빠른 시작 가이드

박규형님의 규제 가이드라인 자동화 시스템을 실행하는 단계별 가이드입니다.

---

## 📋 사전 요구사항

### 1. Python 확인

```bash
python3 --version
# Python 3.8 이상 필요
```

Python이 없다면:
```bash
# Mac
brew install python
```

---

## 🚀 3단계로 시작하기

### Step 1: 패키지 설치 (2분)

```bash
cd .claude/skills/regulatory-collector
pip install -r requirements.txt
```

**예상 출력:**
```
Successfully installed selenium-4.16.0 webdriver-manager-4.0.1 ...
```

---

### Step 2: API 키 설정 (3분)

```bash
python scripts/setup_api_keys.py
```

**Claude API 키 발급:**
1. https://console.anthropic.com/ 접속
2. 로그인 또는 회원가입
3. Settings > API Keys 메뉴
4. "Create Key" 클릭
5. 생성된 키 복사 (sk-ant-api...)

**프롬프트에 붙여넣기:**
```
Claude API 키를 입력하세요 (sk-ant-api...): [여기에 붙여넣기]
```

**확인:**
```bash
python scripts/setup_api_keys.py --show
```

---

### Step 3: 첫 실행! (5-10분)

```bash
# 테스트 실행 (FDA에서 5개만 수집)
python scripts/collect_guidelines.py --agency fda --max-results 5
```

**진행 과정:**
```
🔍 규제 가이드라인 수집 시작
============================================================
FDA 수집 시작
  ████████████████████ 5 collected
============================================================
AI 분류 시작
  ████████████████████ 5/5
============================================================
AI 번역 시작
  ████████████████████ 5/5
============================================================
Excel 파일 생성 시작
  ✓ outputs/excel/regulatory_guidelines_20260117.xlsx
============================================================
✅ 수집 완료!
총 수집: 5개
소요 시간: 245.3초 (4.1분)

📄 Excel 파일: /Users/.../outputs/excel/regulatory_guidelines_20260117.xlsx

다음 명령어로 열기:
  open /Users/.../outputs/excel/regulatory_guidelines_20260117.xlsx
```

**Excel 파일 열기:**
```bash
open outputs/excel/regulatory_guidelines_*.xlsx
```

---

## 📊 결과 확인

Excel 파일에는 2개 시트가 있습니다:

### Sheet 1: Summary
- 수집 일시
- 총 개수
- 기관별 통계
- 카테고리별 통계

### Sheet 2: Guidelines
| 열 | 내용 |
|----|------|
| Agency | FDA/EMA/PMDA/MFDS |
| Title | 원문 제목 |
| Title (KR) | 한글 번역 제목 |
| Category | 분류 카테고리 |
| Confidence | AI 분류 신뢰도 |
| Published Date | 발행일 |
| URL | 원문 링크 |
| Summary | 원문 요약 |
| Summary (KR) | 한글 번역 요약 |

---

## 🎯 실전 사용법

### 전체 수집 (50개)

```bash
python scripts/collect_guidelines.py --agency fda --max-results 50
```

### 커스텀 키워드

```bash
python scripts/collect_guidelines.py --agency fda --keywords "CAR-T,stem cell,CRISPR"
```

### 브라우저 표시 (디버깅)

```bash
python scripts/collect_guidelines.py --agency fda --max-results 5 --no-headless
```

---

## 🔧 문제 해결

### 오류 1: ModuleNotFoundError

```bash
pip install -r requirements.txt --upgrade
```

### 오류 2: API 키 오류

```bash
python scripts/setup_api_keys.py --show
python scripts/setup_api_keys.py  # 재설정
```

### 오류 3: ChromeDriver 오류

```bash
# ChromeDriver는 자동 설치됨
# 첫 실행 시 다운로드 시간이 소요될 수 있음
```

### 오류 4: 웹사이트 접속 실패

- VPN 비활성화 시도
- 인터넷 연결 확인
- `--no-headless` 옵션으로 브라우저 확인

---

## 📈 다음 단계

### 정기 실행 설정

주 2-3회 자동 실행:

```bash
# 실행 스크립트 생성
cat > ~/run_collector.sh << 'EOF'
#!/bin/bash
cd /Users/parkkyu-hyung/Downloads/gpters-20th-duwls-templates-main/.claude/skills/regulatory-collector
python scripts/collect_guidelines.py --agency fda --max-results 50
EOF

chmod +x ~/run_collector.sh
```

**수동 실행:**
```bash
~/run_collector.sh
```

### Phase 2 기능 (선택)
- Notion 데이터베이스 연동
- Gmail 자동 발송
- PDF 보고서 생성

---

## 💡 팁

### 빠른 재실행

```bash
# alias 설정 (~/.zshrc 또는 ~/.bashrc에 추가)
alias collect-regs="cd /Users/parkkyu-hyung/Downloads/gpters-20th-duwls-templates-main/.claude/skills/regulatory-collector && python scripts/collect_guidelines.py --agency fda"

# 사용
collect-regs --max-results 10
```

### API 사용량 절약

```bash
# 최소한만 수집 (테스트)
python scripts/collect_guidelines.py --agency fda --max-results 5

# 배치 크기 조정 (분류/번역 시)
# classifier.py와 translator.py의 batch_size 파라미터 조정
```

---

## 📞 지원

문제가 발생하면:

1. **SKILL.md** 파일의 에러 처리 섹션 확인
2. **로그 확인**: 터미널 출력에서 오류 메시지 찾기
3. **API 키 테스트**: `python scripts/setup_api_keys.py --test`

---

**🎉 축하합니다! 연간 390시간을 절약하는 자동화 시스템 완성!**
