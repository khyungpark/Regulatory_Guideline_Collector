#!/bin/bash

echo "================================================"
echo "GitHub 업로드 가이드"
echo "================================================"
echo ""
echo "1단계: GitHub에서 새 Repository를 먼저 만드세요"
echo "   → https://github.com/new"
echo "   → Repository 이름: regulatory-guideline-collector"
echo "   → Private 선택"
echo "   → README, .gitignore 체크 안 함"
echo ""
echo "2단계: Repository 생성 후 URL을 복사하세요"
echo "   예: https://github.com/your-username/regulatory-guideline-collector.git"
echo ""
read -p "Repository URL을 입력하세요: " REPO_URL

if [ -z "$REPO_URL" ]; then
    echo "❌ URL이 입력되지 않았습니다."
    exit 1
fi

echo ""
echo "================================================"
echo "Git 초기화 및 업로드 시작..."
echo "================================================"

# Git 초기화
git init
echo "✓ Git 초기화 완료"

# 모든 파일 추가
git add .
echo "✓ 파일 추가 완료"

# 커밋
git commit -m "Initial commit: FDA regulatory guideline collector

- FDA 가이드라인 자동 수집 시스템
- AI 기반 분류 및 번역
- Excel 출력 기능
- Phase 1 MVP 완성"
echo "✓ 커밋 완료"

# 원격 저장소 추가
git branch -M main
git remote add origin "$REPO_URL"
echo "✓ 원격 저장소 연결 완료"

# 업로드
echo ""
echo "GitHub에 업로드 중..."
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "================================================"
    echo "✅ GitHub 업로드 완료!"
    echo "================================================"
    echo ""
    echo "Repository URL:"
    echo "$REPO_URL"
    echo ""
    echo "브라우저에서 확인하세요:"
    echo "${REPO_URL%.git}"
else
    echo ""
    echo "❌ 업로드 실패"
    echo "GitHub 로그인이 필요할 수 있습니다."
    echo ""
    echo "다음 명령어를 실행하세요:"
    echo "  git config --global user.name \"Your Name\""
    echo "  git config --global user.email \"your.email@example.com\""
    echo ""
    echo "그 다음 다시 시도:"
    echo "  bash upload_to_github.sh"
fi
