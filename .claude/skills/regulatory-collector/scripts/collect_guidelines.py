#!/usr/bin/env python3
"""
규제 가이드라인 자동 수집 메인 스크립트

FDA, EMA, PMDA, MFDS 규제 기관에서 가이드라인을 자동으로 수집하고,
AI 기반 분류 및 번역 후 Excel 파일로 출력합니다.

Usage:
    python collect_guidelines.py --agency fda --max-results 10
    python collect_guidelines.py --all
    python collect_guidelines.py --agency fda --agency ema --keywords "CAR-T,stem cell"
"""

import argparse
import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict

# 프로젝트 루트를 Python 경로에 추가
script_dir = Path(__file__).parent
sys.path.insert(0, str(script_dir))

try:
    import yaml
except ImportError:
    print("ERROR: pyyaml이 설치되어 있지 않습니다.")
    print("다음 명령어를 실행하세요: pip install -r requirements.txt")
    sys.exit(1)

try:
    from scrapers import FDAScraper
    from classifier import GuidelineClassifier
    from translator import GuidelineTranslator
    from exporters import ExcelExporter
except ImportError as e:
    print(f"ERROR: 모듈 import 실패: {e}")
    print("requirements.txt의 모든 패키지가 설치되었는지 확인하세요.")
    sys.exit(1)


class GuidelineCollector:
    """
    규제 가이드라인 수집 메인 클래스

    전체 파이프라인을 관리합니다:
    1. 웹 스크래핑
    2. AI 분류
    3. AI 번역
    4. Excel 출력
    """

    def __init__(self, headless: bool = True):
        """
        Args:
            headless: 브라우저 헤드리스 모드
        """
        self.headless = headless

        # 로거 설정
        self.logger = self._setup_logger()

        # 설정 로드
        self.config = self._load_config()

        self.logger.info("Guideline Collector 초기화 완료")

    def _setup_logger(self) -> logging.Logger:
        """로거 설정"""
        logger = logging.getLogger("regulatory_collector")
        logger.setLevel(logging.INFO)

        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)

        return logger

    def _load_config(self) -> Dict:
        """설정 파일 로드"""
        config_dir = script_dir.parent / "config"

        # keywords.yaml 로드
        keywords_path = config_dir / "keywords.yaml"
        if keywords_path.exists():
            with open(keywords_path, 'r', encoding='utf-8') as f:
                keywords_config = yaml.safe_load(f)
        else:
            keywords_config = {'base_keywords': ['cell therapy', 'gene therapy']}

        return {
            'keywords': keywords_config
        }

    def collect(
        self,
        agencies: List[str],
        keywords: List[str] = None,
        max_results: int = 50
    ) -> List[Dict]:
        """
        가이드라인 수집

        Args:
            agencies: 수집할 기관 리스트 (예: ['fda', 'ema'])
            keywords: 검색 키워드 (없으면 config에서 로드)
            max_results: 기관당 최대 수집 개수

        Returns:
            수집된 가이드라인 리스트
        """
        # 키워드 설정
        if keywords is None:
            keywords = self.config['keywords'].get('base_keywords', [])

        self.logger.info(f"수집 시작: 기관={agencies}, 키워드={keywords}, 최대={max_results}")

        all_guidelines = []

        # 각 기관별 수집
        for agency in agencies:
            self.logger.info(f"\n{'='*60}")
            self.logger.info(f"{agency.upper()} 수집 시작")
            self.logger.info(f"{'='*60}")

            try:
                guidelines = self._scrape_agency(agency, keywords, max_results)
                all_guidelines.extend(guidelines)

                self.logger.info(f"{agency.upper()}: {len(guidelines)}개 수집 완료")

            except Exception as e:
                self.logger.error(f"{agency.upper()} 수집 실패: {e}")
                continue

        self.logger.info(f"\n총 수집 완료: {len(all_guidelines)}개")

        return all_guidelines

    def _scrape_agency(
        self,
        agency: str,
        keywords: List[str],
        max_results: int
    ) -> List[Dict]:
        """
        특정 기관에서 스크래핑

        Args:
            agency: 기관 ID (fda, ema, pmda, mfds)
            keywords: 검색 키워드
            max_results: 최대 수집 개수

        Returns:
            수집된 가이드라인 리스트
        """
        agency = agency.lower()

        # 현재는 FDA만 구현
        if agency == 'fda':
            with FDAScraper(headless=self.headless) as scraper:
                return scraper.scrape(keywords, max_results)

        elif agency in ['ema', 'pmda', 'mfds']:
            self.logger.warning(f"{agency.upper()} 스크래퍼는 아직 구현되지 않았습니다 (Phase 1 MVP)")
            return []

        else:
            self.logger.error(f"알 수 없는 기관: {agency}")
            return []

    def classify(self, guidelines: List[Dict]) -> List[Dict]:
        """
        AI 기반 분류

        Args:
            guidelines: 가이드라인 리스트

        Returns:
            분류 결과가 추가된 가이드라인 리스트
        """
        if not guidelines:
            return guidelines

        self.logger.info(f"\n{'='*60}")
        self.logger.info("AI 분류 시작")
        self.logger.info(f"{'='*60}")

        try:
            classifier = GuidelineClassifier()
            classified = classifier.classify_batch(guidelines)

            self.logger.info("AI 분류 완료")
            return classified

        except Exception as e:
            self.logger.error(f"분류 실패: {e}")
            return guidelines

    def translate(self, guidelines: List[Dict]) -> List[Dict]:
        """
        AI 기반 번역

        Args:
            guidelines: 가이드라인 리스트

        Returns:
            번역 결과가 추가된 가이드라인 리스트
        """
        if not guidelines:
            return guidelines

        self.logger.info(f"\n{'='*60}")
        self.logger.info("AI 번역 시작")
        self.logger.info(f"{'='*60}")

        try:
            translator = GuidelineTranslator()
            translated = translator.translate_batch(guidelines)

            self.logger.info("AI 번역 완료")
            return translated

        except Exception as e:
            self.logger.error(f"번역 실패: {e}")
            return guidelines

    def export_excel(self, guidelines: List[Dict], output_dir: Path = None) -> Path:
        """
        Excel 파일로 출력

        Args:
            guidelines: 가이드라인 리스트
            output_dir: 출력 디렉토리

        Returns:
            생성된 파일 경로
        """
        if not guidelines:
            self.logger.warning("출력할 데이터가 없습니다")
            return None

        self.logger.info(f"\n{'='*60}")
        self.logger.info("Excel 파일 생성 시작")
        self.logger.info(f"{'='*60}")

        try:
            exporter = ExcelExporter(output_dir=output_dir)
            output_path = exporter.export(guidelines)

            self.logger.info(f"Excel 파일 생성 완료: {output_path}")
            return output_path

        except Exception as e:
            self.logger.error(f"Excel 생성 실패: {e}")
            return None

    def run(
        self,
        agencies: List[str],
        keywords: List[str] = None,
        max_results: int = 50,
        output_dir: Path = None
    ) -> Dict:
        """
        전체 파이프라인 실행

        Args:
            agencies: 수집할 기관 리스트
            keywords: 검색 키워드
            max_results: 기관당 최대 수집 개수
            output_dir: 출력 디렉토리

        Returns:
            실행 결과 요약
        """
        start_time = datetime.now()

        self.logger.info("\n" + "=" * 60)
        self.logger.info("🔍 규제 가이드라인 수집 시작")
        self.logger.info("=" * 60)

        # 1. 수집
        guidelines = self.collect(agencies, keywords, max_results)

        if not guidelines:
            self.logger.warning("수집된 데이터가 없습니다")
            return {
                'status': 'no_data',
                'total': 0
            }

        # 2. 분류
        guidelines = self.classify(guidelines)

        # 3. 번역
        guidelines = self.translate(guidelines)

        # 4. Excel 출력
        output_path = self.export_excel(guidelines, output_dir)

        # 완료
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()

        self.logger.info("\n" + "=" * 60)
        self.logger.info("✅ 수집 완료!")
        self.logger.info("=" * 60)
        self.logger.info(f"총 수집: {len(guidelines)}개")
        self.logger.info(f"소요 시간: {duration:.1f}초 ({duration/60:.1f}분)")

        if output_path:
            self.logger.info(f"\n📄 Excel 파일: {output_path}")
            self.logger.info(f"\n다음 명령어로 열기:")
            self.logger.info(f"  open {output_path}")

        # 통계
        stats = self._calculate_statistics(guidelines)

        self.logger.info(f"\n📊 카테고리별 통계:")
        for category, count in stats['by_category'].items():
            self.logger.info(f"  - {category}: {count}개")

        return {
            'status': 'success',
            'total': len(guidelines),
            'output_path': str(output_path) if output_path else None,
            'duration_seconds': duration,
            'statistics': stats
        }

    def _calculate_statistics(self, guidelines: List[Dict]) -> Dict:
        """통계 계산"""
        stats = {
            'by_agency': {},
            'by_category': {}
        }

        for g in guidelines:
            agency = g.get('agency', 'Unknown')
            category = g.get('category_name', g.get('category', 'Unknown'))

            stats['by_agency'][agency] = stats['by_agency'].get(agency, 0) + 1
            stats['by_category'][category] = stats['by_category'].get(category, 0) + 1

        return stats


def main():
    """메인 함수"""
    parser = argparse.ArgumentParser(
        description='규제 가이드라인 자동 수집 시스템',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
예시:
  FDA에서 10개 수집:
    python collect_guidelines.py --agency fda --max-results 10

  모든 기관에서 수집:
    python collect_guidelines.py --all

  커스텀 키워드로 수집:
    python collect_guidelines.py --agency fda --keywords "CAR-T,stem cell"

  여러 기관 선택:
    python collect_guidelines.py --agency fda --agency ema --max-results 20
        """
    )

    parser.add_argument(
        '--agency',
        action='append',
        choices=['fda', 'ema', 'pmda', 'mfds'],
        help='수집할 기관 선택 (여러 번 사용 가능)'
    )

    parser.add_argument(
        '--all',
        action='store_true',
        help='모든 기관에서 수집 (현재는 FDA만 지원)'
    )

    parser.add_argument(
        '--keywords',
        type=str,
        help='검색 키워드 (쉼표로 구분, 예: "cell therapy,gene therapy")'
    )

    parser.add_argument(
        '--max-results',
        type=int,
        default=50,
        help='기관당 최대 수집 개수 (기본: 50)'
    )

    parser.add_argument(
        '--output-dir',
        type=str,
        help='출력 디렉토리 경로'
    )

    parser.add_argument(
        '--headless',
        action='store_true',
        default=True,
        help='브라우저 헤드리스 모드 (기본: True)'
    )

    parser.add_argument(
        '--no-headless',
        dest='headless',
        action='store_false',
        help='브라우저 표시 모드'
    )

    args = parser.parse_args()

    # 기관 선택
    if args.all:
        agencies = ['fda']  # Phase 1에서는 FDA만
    elif args.agency:
        agencies = args.agency
    else:
        print("오류: --agency 또는 --all 옵션을 지정해야 합니다")
        parser.print_help()
        sys.exit(1)

    # 키워드 파싱
    keywords = None
    if args.keywords:
        keywords = [k.strip() for k in args.keywords.split(',')]

    # 출력 디렉토리
    output_dir = Path(args.output_dir) if args.output_dir else None

    # 실행
    try:
        collector = GuidelineCollector(headless=args.headless)

        result = collector.run(
            agencies=agencies,
            keywords=keywords,
            max_results=args.max_results,
            output_dir=output_dir
        )

        # JSON 결과 출력 (자동화 연동용)
        print("\n" + json.dumps(result, indent=2, ensure_ascii=False))

        sys.exit(0)

    except KeyboardInterrupt:
        print("\n\n사용자에 의해 중단되었습니다")
        sys.exit(1)

    except Exception as e:
        print(f"\n오류 발생: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
