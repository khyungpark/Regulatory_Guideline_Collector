#!/usr/bin/env python3
"""
AI 기반 규제 문서 번역 시스템

Claude API를 사용하여 영어/일본어 가이드라인을 한국어로 번역합니다.

번역 대상:
- 제목 (title)
- 요약 (summary)

기술 용어는 원문을 유지하며, 자연스러운 한국어로 번역합니다.
"""

import logging
import os
import time
from pathlib import Path
from typing import Dict, List, Optional

try:
    from anthropic import Anthropic
except ImportError:
    raise ImportError(
        "anthropic 패키지가 설치되어 있지 않습니다.\n"
        "다음 명령어를 실행하세요: pip install anthropic"
    )

try:
    from dotenv import load_dotenv
except ImportError:
    raise ImportError(
        "python-dotenv 패키지가 설치되어 있지 않습니다.\n"
        "다음 명령어를 실행하세요: pip install python-dotenv"
    )


class GuidelineTranslator:
    """
    규제 가이드라인 자동 번역기

    Claude API를 사용하여 제목과 요약을 한국어로 번역합니다.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Args:
            api_key: Anthropic API 키 (없으면 .env에서 로드)
        """
        # .env 파일 로드
        self._load_env()

        # API 키 설정
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')

        if not self.api_key:
            raise ValueError(
                "API 키가 설정되지 않았습니다.\n"
                "setup_api_keys.py를 실행하거나 .env 파일을 확인하세요."
            )

        # Claude 클라이언트 초기화
        self.client = Anthropic(api_key=self.api_key)

        # 로거 설정
        self.logger = logging.getLogger("regulatory_collector.translator")
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - Translator - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

        self.logger.info("번역기 초기화 완료")

    def _load_env(self):
        """환경 변수 로드"""
        script_dir = Path(__file__).parent
        skill_dir = script_dir.parent
        env_path = skill_dir / "config" / ".env"

        if env_path.exists():
            load_dotenv(env_path)

    def translate(self, guideline: Dict) -> Dict:
        """
        단일 가이드라인 번역

        Args:
            guideline: 가이드라인 데이터 (title, summary 포함)

        Returns:
            번역 결과가 추가된 가이드라인 데이터
        """
        title = guideline.get('title', '')
        summary = guideline.get('summary', '')

        if not title:
            self.logger.warning("제목이 없는 문서는 번역 불가")
            return guideline

        try:
            # 제목 번역
            title_kr = self._translate_text(title, is_title=True)
            guideline['title_kr'] = title_kr

            # 요약 번역 (있으면)
            if summary:
                summary_kr = self._translate_text(summary, is_title=False)
                guideline['summary_kr'] = summary_kr
            else:
                guideline['summary_kr'] = ''

            self.logger.info(f"번역 완료: {title[:50]}...")

        except Exception as e:
            self.logger.error(f"번역 실패: {e}")
            guideline['title_kr'] = title  # 실패 시 원문 유지
            guideline['summary_kr'] = summary

        return guideline

    def translate_batch(
        self,
        guidelines: List[Dict],
        batch_size: int = 10,
        delay: float = 1.0
    ) -> List[Dict]:
        """
        여러 가이드라인 일괄 번역

        Args:
            guidelines: 가이드라인 리스트
            batch_size: 배치 크기 (API 호출 간격 조절용)
            delay: 배치 간 대기 시간 (초)

        Returns:
            번역 결과가 추가된 가이드라인 리스트
        """
        total = len(guidelines)
        self.logger.info(f"일괄 번역 시작: {total}개")

        translated = []

        for idx, guideline in enumerate(guidelines, 1):
            self.logger.info(f"번역 중: {idx}/{total}")

            translated_guideline = self.translate(guideline)
            translated.append(translated_guideline)

            # 배치 크기마다 대기
            if idx % batch_size == 0 and idx < total:
                self.logger.info(f"{delay}초 대기 중...")
                time.sleep(delay)

        self.logger.info(f"일괄 번역 완료: {len(translated)}개")

        return translated

    def _translate_text(self, text: str, is_title: bool = False) -> str:
        """
        텍스트 번역

        Args:
            text: 번역할 텍스트
            is_title: 제목 여부 (번역 스타일 조정)

        Returns:
            번역된 텍스트
        """
        if not text.strip():
            return ""

        # 프롬프트 구성
        if is_title:
            prompt = f"""다음 규제 가이드라인 제목을 한국어로 번역하세요.

원문: {text}

번역 지침:
1. 전문적이고 정확한 번역
2. 기술 용어는 원문 병기 (예: CMC (Chemistry, Manufacturing, and Control))
3. 약어는 풀어서 설명 (처음 등장 시)
4. 자연스러운 한국어 어순

번역문만 출력하세요 (설명 없이):"""
        else:
            prompt = f"""다음 규제 가이드라인 요약문을 한국어로 번역하세요.

원문: {text}

번역 지침:
1. 핵심 내용이 명확하게 전달되도록
2. 기술 용어는 영문 병기
3. 전문가가 읽기 편한 자연스러운 문체
4. 문단 구조 유지

번역문만 출력하세요 (설명 없이):"""

        try:
            # Claude API 호출
            message = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=1000,
                temperature=0.3,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # 응답 추출
            translated = message.content[0].text.strip()

            # 불필요한 따옴표 제거
            translated = translated.strip('"\'')

            return translated

        except Exception as e:
            self.logger.error(f"번역 API 호출 실패: {e}")
            raise

    def translate_fields(
        self,
        guidelines: List[Dict],
        fields: List[str] = None
    ) -> List[Dict]:
        """
        특정 필드만 선택적 번역

        Args:
            guidelines: 가이드라인 리스트
            fields: 번역할 필드 리스트 (기본: ['title', 'summary'])

        Returns:
            번역 결과가 추가된 가이드라인 리스트
        """
        if fields is None:
            fields = ['title', 'summary']

        self.logger.info(f"선택적 번역 시작: {len(guidelines)}개, 필드: {fields}")

        for guideline in guidelines:
            for field in fields:
                value = guideline.get(field, '')

                if value:
                    try:
                        is_title = (field == 'title')
                        translated = self._translate_text(value, is_title)
                        guideline[f'{field}_kr'] = translated
                    except Exception as e:
                        self.logger.error(f"{field} 번역 실패: {e}")
                        guideline[f'{field}_kr'] = value

        return guidelines


# 테스트 코드
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    # 테스트 데이터
    test_guidelines = [
        {
            "title": "Chemistry, Manufacturing, and Control (CMC) Information for Human Gene Therapy Investigational New Drug Applications (INDs)",
            "summary": "This guidance provides recommendations to sponsors on CMC information that should be submitted in an IND for a human gene therapy product.",
            "url": "https://example.com/1"
        },
        {
            "title": "Considerations for the Design of Early-Phase Clinical Trials of Cellular and Gene Therapy Products",
            "summary": "This guidance addresses the design of early-phase clinical trials of cellular and gene therapy products, including patient population selection and dose escalation strategies.",
            "url": "https://example.com/2"
        },
        {
            "title": "Long Term Follow-Up After Administration of Human Gene Therapy Products",
            "summary": "This document provides guidance on conducting long-term follow-up observations of patients who receive gene therapy products.",
            "url": "https://example.com/3"
        }
    ]

    print("=" * 60)
    print("Guideline Translator 테스트")
    print("=" * 60)

    try:
        translator = GuidelineTranslator()

        translated = translator.translate_batch(test_guidelines, batch_size=5)

        print("\n번역 결과:")
        print("-" * 60)

        for idx, guideline in enumerate(translated, 1):
            print(f"\n{idx}. 원문 제목:")
            print(f"   {guideline['title']}")
            print(f"\n   번역 제목:")
            print(f"   {guideline['title_kr']}")

            if guideline.get('summary'):
                print(f"\n   원문 요약:")
                print(f"   {guideline['summary'][:100]}...")
                print(f"\n   번역 요약:")
                print(f"   {guideline['summary_kr'][:100]}...")

    except Exception as e:
        print(f"\n오류 발생: {e}")
        print("API 키를 확인하세요: python scripts/setup_api_keys.py --show")
