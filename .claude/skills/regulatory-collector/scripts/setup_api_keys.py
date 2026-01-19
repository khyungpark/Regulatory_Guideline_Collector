#!/usr/bin/env python3
"""
Regulatory Guideline Collector - API 키 설정 스크립트

사용자로부터 API 키를 입력받아 .env 파일에 저장합니다.

Usage:
    python setup_api_keys.py                      # 대화형 입력
    python setup_api_keys.py --api-key KEY        # 직접 지정
    python setup_api_keys.py --show               # 현재 설정 확인
    python setup_api_keys.py --test               # API 연결 테스트
"""

import argparse
import os
import sys
from pathlib import Path


def get_env_path() -> Path:
    """config/.env 파일 경로 반환"""
    # 스크립트 위치에서 상위 디렉토리로 이동
    script_dir = Path(__file__).parent  # scripts/
    skill_dir = script_dir.parent       # regulatory-collector/
    config_dir = skill_dir / "config"
    return config_dir / ".env"


def load_env(env_path: Path) -> dict:
    """기존 .env 파일 로드"""
    if not env_path.exists():
        return {}

    env_vars = {}
    try:
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # 주석이나 빈 줄 무시
                if not line or line.startswith('#'):
                    continue
                # KEY=VALUE 형식 파싱
                if '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip()
    except Exception as e:
        print(f"⚠️  .env 파일 읽기 오류: {e}")

    return env_vars


def save_env(env_path: Path, env_vars: dict):
    """환경 변수를 .env 파일에 저장"""
    # 디렉토리 생성
    env_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        with open(env_path, 'w', encoding='utf-8') as f:
            f.write("# Regulatory Guideline Collector - API 설정\n")
            f.write("# 이 파일은 자동 생성되었습니다.\n")
            f.write("# 절대 Git에 커밋하지 마세요!\n\n")

            # 필수 API 키
            f.write("# AI 분류 및 번역 (필수)\n")
            if 'ANTHROPIC_API_KEY' in env_vars:
                f.write(f"ANTHROPIC_API_KEY={env_vars['ANTHROPIC_API_KEY']}\n")
            else:
                f.write("# ANTHROPIC_API_KEY=sk-ant-api...\n")

            f.write("\n# 대안 AI API (선택)\n")
            if 'OPENAI_API_KEY' in env_vars:
                f.write(f"OPENAI_API_KEY={env_vars['OPENAI_API_KEY']}\n")
            else:
                f.write("# OPENAI_API_KEY=sk-...\n")

            f.write("\n# Phase 2: Notion 연동 (선택)\n")
            if 'NOTION_API_KEY' in env_vars:
                f.write(f"NOTION_API_KEY={env_vars['NOTION_API_KEY']}\n")
            if 'NOTION_DATABASE_ID' in env_vars:
                f.write(f"NOTION_DATABASE_ID={env_vars['NOTION_DATABASE_ID']}\n")

            f.write("\n# Phase 2: Gmail 연동 (선택)\n")
            if 'GMAIL_CREDENTIALS_FILE' in env_vars:
                f.write(f"GMAIL_CREDENTIALS_FILE={env_vars['GMAIL_CREDENTIALS_FILE']}\n")

            f.write("\n# 기본 설정\n")
            settings = {
                'DEFAULT_MAX_RESULTS': '50',
                'HEADLESS_BROWSER': 'true',
                'LOG_LEVEL': 'INFO'
            }
            for key, default in settings.items():
                value = env_vars.get(key, default)
                f.write(f"{key}={value}\n")

    except Exception as e:
        print(f"❌ .env 파일 저장 오류: {e}")
        sys.exit(1)


def mask_api_key(key: str) -> str:
    """API 키 마스킹 (앞 8자, 뒤 4자만 표시)"""
    if not key or len(key) < 16:
        return "***"
    return f"{key[:8]}...{key[-4:]}"


def test_api_connection(api_key: str) -> bool:
    """Claude API 연결 테스트"""
    try:
        import anthropic

        print("🔍 API 연결 테스트 중...")
        client = anthropic.Anthropic(api_key=api_key)

        # 간단한 테스트 메시지
        message = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=10,
            messages=[{"role": "user", "content": "Hi"}]
        )

        print("✅ API 연결 성공!")
        return True

    except ImportError:
        print("⚠️  anthropic 패키지가 설치되지 않았습니다.")
        print("   pip install anthropic 를 실행하세요.")
        return False
    except Exception as e:
        print(f"❌ API 연결 실패: {e}")
        print("   API 키를 확인해주세요.")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Regulatory Guideline Collector - API 키 설정',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
예시:
  대화형 입력:         python setup_api_keys.py
  직접 지정:           python setup_api_keys.py --api-key sk-ant-api...
  현재 설정 확인:      python setup_api_keys.py --show
  API 연결 테스트:     python setup_api_keys.py --test
        """
    )
    parser.add_argument('--api-key', help='Claude API 키')
    parser.add_argument('--show', action='store_true', help='현재 설정 확인')
    parser.add_argument('--test', action='store_true', help='API 연결 테스트')

    args = parser.parse_args()

    env_path = get_env_path()

    # 현재 설정 확인
    if args.show:
        if env_path.exists():
            env_vars = load_env(env_path)
            print("📋 현재 설정")
            print("-" * 50)
            print(f"설정 파일: {env_path}")
            print()

            anthropic_key = env_vars.get('ANTHROPIC_API_KEY', '')
            if anthropic_key:
                print(f"✅ Claude API 키: {mask_api_key(anthropic_key)}")
            else:
                print("❌ Claude API 키: (설정되지 않음)")

            openai_key = env_vars.get('OPENAI_API_KEY', '')
            if openai_key:
                print(f"✅ OpenAI API 키: {mask_api_key(openai_key)}")

            notion_key = env_vars.get('NOTION_API_KEY', '')
            if notion_key:
                print(f"✅ Notion API 키: {mask_api_key(notion_key)}")
        else:
            print(f"⚠️  설정 파일이 없습니다: {env_path}")
            print("   python setup_api_keys.py 를 실행하여 설정하세요.")
        return

    # API 연결 테스트
    if args.test:
        env_vars = load_env(env_path)
        api_key = env_vars.get('ANTHROPIC_API_KEY', '')
        if not api_key:
            print("❌ API 키가 설정되지 않았습니다.")
            print("   python setup_api_keys.py 를 먼저 실행하세요.")
            sys.exit(1)

        test_api_connection(api_key)
        return

    # API 키 설정
    api_key = args.api_key

    if not api_key:
        # 대화형 입력
        print("=" * 60)
        print("🔑 Regulatory Guideline Collector - API 키 설정")
        print("=" * 60)
        print()
        print(f"📂 설정 파일: {env_path}")
        print()
        print("📖 Claude API 키 발급 방법:")
        print("   1. https://console.anthropic.com/ 접속")
        print("   2. 로그인 또는 회원가입")
        print("   3. Settings > API Keys 메뉴로 이동")
        print("   4. 'Create Key' 버튼 클릭")
        print("   5. 생성된 API 키 복사 (sk-ant-api...)")
        print()
        print("💡 무료 크레딧: 새 계정은 $5 무료 크레딧 제공")
        print()

        try:
            api_key = input("Claude API 키를 입력하세요 (sk-ant-api...): ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n❌ 취소되었습니다.")
            sys.exit(1)

    # API 키 검증
    if not api_key:
        print("❌ API 키가 입력되지 않았습니다.")
        sys.exit(1)

    if not api_key.startswith('sk-ant-'):
        print("⚠️  경고: Claude API 키는 보통 'sk-ant-'로 시작합니다.")
        print("   입력한 키가 올바른지 확인하세요.")
        try:
            confirm = input("계속 진행하시겠습니까? (y/n): ").strip().lower()
            if confirm != 'y':
                print("❌ 취소되었습니다.")
                sys.exit(1)
        except (KeyboardInterrupt, EOFError):
            print("\n❌ 취소되었습니다.")
            sys.exit(1)

    # 기존 설정 로드 및 업데이트
    env_vars = load_env(env_path)
    env_vars['ANTHROPIC_API_KEY'] = api_key

    # 저장
    save_env(env_path, env_vars)

    print()
    print("=" * 60)
    print("✅ API 키가 저장되었습니다!")
    print("=" * 60)
    print(f"📂 파일: {env_path}")
    print(f"🔑 키: {mask_api_key(api_key)}")
    print()

    # API 연결 테스트 제안
    print("🔍 API 연결을 테스트하시겠습니까?")
    try:
        test_confirm = input("테스트 실행 (y/n): ").strip().lower()
        if test_confirm == 'y':
            print()
            test_api_connection(api_key)
    except (KeyboardInterrupt, EOFError):
        print()

    print()
    print("🎉 설정 완료!")
    print()
    print("📋 다음 단계:")
    print("   1. 테스트 수집: python scripts/collect_guidelines.py --agency fda --max-results 5")
    print("   2. 전체 수집: python scripts/collect_guidelines.py --all")
    print("   3. 자세한 사용법: 'SKILL.md' 파일 참조")
    print()


if __name__ == "__main__":
    main()
