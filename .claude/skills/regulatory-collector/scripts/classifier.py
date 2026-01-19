#!/usr/bin/env python3
"""
AI 기반 규제 문서 분류 시스템

Claude API를 사용하여 수집된 가이드라인을 자동으로 분류합니다.

카테고리:
- clinical_trials: 임상시험 관련
- non_clinical: 비임상시험 관련
- cmc_quality: 품질관리 (CMC)
- safety_efficacy: 안전성/유효성
- other: 기타
"""

import json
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

try:
    import yaml
except ImportError:
    raise ImportError(
        "pyyaml 패키지가 설치되어 있지 않습니다.\n"
        "다음 명령어를 실행하세요: pip install pyyaml"
    )


class GuidelineClassifier:
    """
    규제 가이드라인 자동 분류기

    Claude API를 사용하여 문서를 5개 카테고리로 분류합니다.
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
        self.logger = logging.getLogger("regulatory_collector.classifier")
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - Classifier - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

        # 카테고리 정의 로드
        self.categories = self._load_categories()

        self.logger.info("분류기 초기화 완료")

    def _load_env(self):
        """환경 변수 로드"""
        # 스크립트 위치에서 config/.env 파일 찾기
        script_dir = Path(__file__).parent
        skill_dir = script_dir.parent
        env_path = skill_dir / "config" / ".env"

        if env_path.exists():
            load_dotenv(env_path)

    def _load_categories(self) -> Dict:
        """카테고리 정의 로드"""
        script_dir = Path(__file__).parent
        skill_dir = script_dir.parent
        categories_path = skill_dir / "config" / "categories.yaml"

        if not categories_path.exists():
            self.logger.warning(f"카테고리 파일 없음: {categories_path}")
            return self._get_default_categories()

        try:
            with open(categories_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                return data.get('categories', [])
        except Exception as e:
            self.logger.warning(f"카테고리 파일 로드 실패: {e}")
            return self._get_default_categories()

    def _get_default_categories(self) -> List[Dict]:
        """기본 카테고리 정의"""
        return [
            {"id": "clinical_trials", "name": "임상시험 관련", "name_en": "Clinical Trials"},
            {"id": "non_clinical", "name": "비임상시험 관련", "name_en": "Non-Clinical"},
            {"id": "cmc_quality", "name": "품질관리 (CMC)", "name_en": "CMC/Quality"},
            {"id": "safety_efficacy", "name": "안전성/유효성", "name_en": "Safety/Efficacy"},
            {"id": "other", "name": "기타", "name_en": "Other"}
        ]

    def classify(self, guideline: Dict) -> Dict:
        """
        단일 가이드라인 분류

        Args:
            guideline: 가이드라인 데이터 (title, summary 포함)

        Returns:
            분류 결과가 추가된 가이드라인 데이터
        """
        title = guideline.get('title', '')
        summary = guideline.get('summary', '')

        if not title:
            self.logger.warning("제목이 없는 문서는 분류 불가")
            return self._add_default_classification(guideline)

        try:
            # AI 분류 실행
            result = self._classify_with_ai(title, summary)

            # 결과 추가
            guideline['category'] = result['category']
            guideline['category_name'] = result['category_name']
            guideline['confidence'] = result['confidence']
            guideline['reasoning'] = result.get('reasoning', '')

            self.logger.info(
                f"분류 완료: {result['category']} "
                f"(신뢰도: {result['confidence']:.2f})"
            )

        except Exception as e:
            self.logger.error(f"분류 실패: {e}")
            guideline = self._add_default_classification(guideline)

        return guideline

    def classify_batch(
        self,
        guidelines: List[Dict],
        batch_size: int = 10,
        delay: float = 1.0
    ) -> List[Dict]:
        """
        여러 가이드라인 일괄 분류

        Args:
            guidelines: 가이드라인 리스트
            batch_size: 배치 크기 (API 호출 간격 조절용)
            delay: 배치 간 대기 시간 (초)

        Returns:
            분류 결과가 추가된 가이드라인 리스트
        """
        total = len(guidelines)
        self.logger.info(f"일괄 분류 시작: {total}개")

        classified = []

        for idx, guideline in enumerate(guidelines, 1):
            self.logger.info(f"분류 중: {idx}/{total}")

            classified_guideline = self.classify(guideline)
            classified.append(classified_guideline)

            # 배치 크기마다 대기
            if idx % batch_size == 0 and idx < total:
                self.logger.info(f"{delay}초 대기 중...")
                time.sleep(delay)

        self.logger.info(f"일괄 분류 완료: {len(classified)}개")

        # 통계 출력
        self._print_statistics(classified)

        return classified

    def _classify_with_ai(self, title: str, summary: str) -> Dict:
        """
        Claude API를 사용한 분류

        Args:
            title: 문서 제목
            summary: 문서 요약

        Returns:
            분류 결과 딕셔너리
        """
        # 카테고리 목록 생성
        category_list = "\n".join([
            f"{i+1}. {cat['id']}: {cat['name']} ({cat['name_en']})"
            for i, cat in enumerate(self.categories)
        ])

        # 프롬프트 구성
        prompt = f"""다음 규제 가이드라인 문서를 분류해주세요.

제목: {title}
요약: {summary if summary else '(요약 없음)'}

카테고리 옵션:
{category_list}

다음 JSON 형식으로만 응답하세요:
{{
  "category": "카테고리 ID (예: clinical_trials)",
  "confidence": 0.0~1.0 사이의 신뢰도,
  "reasoning": "분류 근거 (한 문장)"
}}

참고:
- clinical_trials: 임상시험 설계, 수행, IND 관련
- non_clinical: 동물실험, 독성, 약리 관련
- cmc_quality: 제조, GMP, 품질관리 관련
- safety_efficacy: 안전성 평가, 부작용, 약물감시 관련
- other: 위 카테고리에 명확히 속하지 않는 경우

JSON만 출력하세요."""

        try:
            # Claude API 호출
            message = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=500,
                temperature=0.3,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # 응답 파싱
            response_text = message.content[0].text.strip()

            # JSON 추출 (```json ``` 태그 제거)
            if '```json' in response_text:
                response_text = response_text.split('```json')[1].split('```')[0].strip()
            elif '```' in response_text:
                response_text = response_text.split('```')[1].split('```')[0].strip()

            result = json.loads(response_text)

            # 카테고리 ID 검증
            category_id = result.get('category', 'other')
            valid_ids = [cat['id'] for cat in self.categories]

            if category_id not in valid_ids:
                self.logger.warning(f"잘못된 카테고리 ID: {category_id}, 'other'로 설정")
                category_id = 'other'

            # 카테고리 이름 찾기
            category_name = next(
                (cat['name'] for cat in self.categories if cat['id'] == category_id),
                "기타"
            )

            return {
                "category": category_id,
                "category_name": category_name,
                "confidence": float(result.get('confidence', 0.5)),
                "reasoning": result.get('reasoning', '')
            }

        except json.JSONDecodeError as e:
            self.logger.error(f"JSON 파싱 실패: {e}")
            self.logger.error(f"응답: {response_text[:200]}")
            raise

        except Exception as e:
            self.logger.error(f"AI 분류 실패: {e}")
            raise

    def _add_default_classification(self, guideline: Dict) -> Dict:
        """기본 분류 추가 (실패 시)"""
        guideline['category'] = 'other'
        guideline['category_name'] = '기타'
        guideline['confidence'] = 0.0
        guideline['reasoning'] = '분류 실패'
        return guideline

    def _print_statistics(self, guidelines: List[Dict]):
        """분류 통계 출력"""
        stats = {}

        for guideline in guidelines:
            category = guideline.get('category', 'unknown')
            category_name = guideline.get('category_name', 'Unknown')

            if category not in stats:
                stats[category] = {
                    'name': category_name,
                    'count': 0,
                    'total_confidence': 0.0
                }

            stats[category]['count'] += 1
            stats[category]['total_confidence'] += guideline.get('confidence', 0.0)

        self.logger.info("\n" + "=" * 60)
        self.logger.info("분류 통계:")
        self.logger.info("=" * 60)

        for category, data in sorted(stats.items(), key=lambda x: x[1]['count'], reverse=True):
            count = data['count']
            avg_conf = data['total_confidence'] / count if count > 0 else 0.0
            self.logger.info(
                f"{data['name']}: {count}개 (평균 신뢰도: {avg_conf:.2f})"
            )

        self.logger.info("=" * 60)


# 테스트 코드
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    # 테스트 데이터
    test_guidelines = [
        {
            "title": "Chemistry, Manufacturing, and Control (CMC) Information for Human Gene Therapy",
            "summary": "This guidance provides recommendations for CMC information in investigational new drug applications.",
            "url": "https://example.com/1"
        },
        {
            "title": "Considerations for the Design of Early-Phase Clinical Trials of Cellular and Gene Therapy Products",
            "summary": "This guidance addresses clinical trial design for cell and gene therapy products.",
            "url": "https://example.com/2"
        },
        {
            "title": "Preclinical Assessment of Investigational Cellular and Gene Therapy Products",
            "summary": "Recommendations for preclinical studies including animal testing.",
            "url": "https://example.com/3"
        }
    ]

    print("=" * 60)
    print("Guideline Classifier 테스트")
    print("=" * 60)

    try:
        classifier = GuidelineClassifier()

        classified = classifier.classify_batch(test_guidelines)

        print("\n분류 결과:")
        print("-" * 60)

        for idx, guideline in enumerate(classified, 1):
            print(f"\n{idx}. {guideline['title']}")
            print(f"   카테고리: {guideline['category_name']} ({guideline['category']})")
            print(f"   신뢰도: {guideline['confidence']:.2f}")
            print(f"   근거: {guideline['reasoning']}")

    except Exception as e:
        print(f"\n오류 발생: {e}")
        print("API 키를 확인하세요: python scripts/setup_api_keys.py --show")
