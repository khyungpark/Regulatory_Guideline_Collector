#!/usr/bin/env python3
"""
FDA (U.S. Food and Drug Administration) 가이드라인 스크래퍼

FDA 웹사이트에서 세포 및 유전자 치료 관련 가이드라인을 검색하고 수집합니다.

URL: https://www.fda.gov/regulatory-information/search-fda-guidance-documents
"""

import time
from typing import List, Dict
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from .base_scraper import BaseScraper


class FDAScraper(BaseScraper):
    """
    FDA 가이드라인 스크래퍼

    FDA는 동적 DataTable을 사용하므로 JavaScript 로딩을 기다려야 합니다.
    """

    def __init__(self, headless: bool = True):
        """
        Args:
            headless: 헤드리스 모드 활성화 여부
        """
        super().__init__(
            agency_name="FDA",
            base_url="https://www.fda.gov",
            headless=headless,
            max_retries=3,
            retry_delay=2,
            timeout=30
        )

        self.search_url = "https://www.fda.gov/regulatory-information/search-fda-guidance-documents"

    def scrape(self, keywords: List[str], max_results: int = 50) -> List[Dict]:
        """
        FDA 가이드라인 검색 및 수집

        Args:
            keywords: 검색 키워드 리스트
            max_results: 최대 수집 개수

        Returns:
            수집된 가이드라인 리스트
        """
        self.logger.info(f"FDA 가이드라인 수집 시작 (키워드: {keywords}, 최대: {max_results}개)")

        results = []

        try:
            # 1. 검색 페이지 로드
            if not self.load_page(self.search_url):
                self.logger.error("검색 페이지 로딩 실패")
                return results

            # 2. DataTable 로딩 대기
            self.logger.info("DataTable 로딩 대기 중...")
            if not self._wait_for_datatable():
                self.logger.error("DataTable 로딩 실패")
                return results

            # 3. 모든 항목 표시 (Show All)
            self.logger.info("'Show All' 옵션 선택 중...")
            self._set_show_all()
            time.sleep(5)  # 모든 항목 로딩 대기

            # 4. 현재 페이지의 모든 가이드라인 파싱
            self.logger.info("가이드라인 파싱 중...")
            all_guidelines = self._parse_all_guidelines()
            self.logger.info(f"총 {len(all_guidelines)}개 가이드라인 발견")

            # 5. 키워드 필터링
            for keyword in keywords:
                self.logger.info(f"키워드 '{keyword}' 필터링 중...")
                matched = [g for g in all_guidelines
                          if keyword.lower() in g['title'].lower()
                          or keyword.lower() in g.get('summary', '').lower()
                          or keyword.lower() in g.get('topic', '').lower()]
                results.extend(matched)
                self.logger.info(f"'{keyword}': {len(matched)}개 매칭")

                if len(results) >= max_results:
                    break

            self.logger.info(f"FDA 수집 완료: 총 {len(results)}개")

        except Exception as e:
            self.logger.error(f"수집 중 오류 발생: {e}")
            import traceback
            self.logger.error(traceback.format_exc())

        finally:
            # 중복 제거 (URL 기준)
            unique_results = self._remove_duplicates(results)
            self.logger.info(f"중복 제거 후: {len(unique_results)}개")
            return unique_results[:max_results]

    def _wait_for_datatable(self, timeout: int = 30) -> bool:
        """
        DataTable 로딩 대기

        Args:
            timeout: 최대 대기 시간 (초)

        Returns:
            로딩 성공 여부
        """
        try:
            # 페이지 완전 로딩 대기
            self.logger.info("페이지 완전 로딩 대기 중...")
            time.sleep(5)

            # 페이지 소스 저장 (디버깅용)
            self.logger.info("페이지 HTML 저장 중...")
            html = self.get_page_source()
            debug_path = "/tmp/fda_page_debug.html"
            with open(debug_path, 'w', encoding='utf-8') as f:
                f.write(html)
            self.logger.info(f"페이지 HTML 저장됨: {debug_path}")

            # 다양한 셀렉터로 시도
            selectors = [
                ("table", "테이블 요소"),
                ("table.views-table", "views-table 클래스"),
                ("input[type='text']", "텍스트 입력창"),
                ("input[type='search']", "검색 입력창"),
                (".views-table", "views-table 클래스 (점 표기)"),
                ("div.view-content", "view-content div"),
                ("form", "폼 요소")
            ]

            for selector, desc in selectors:
                self.logger.info(f"'{desc}' 검색 중: {selector}")
                if self.wait_for_element(By.CSS_SELECTOR, selector, timeout=5):
                    self.logger.info(f"✓ 발견: {desc}")
                    time.sleep(2)
                    return True
                else:
                    self.logger.warning(f"✗ 미발견: {desc}")

            self.logger.warning("모든 DataTable 요소를 찾을 수 없음")
            return False

        except Exception as e:
            self.logger.error(f"DataTable 대기 중 오류: {e}")
            return False

    def _set_show_all(self):
        """Show All 옵션을 선택하여 모든 항목 표시"""
        try:
            # "Show All" 옵션이 있는 select 찾기
            select = self.driver.find_element(By.NAME, "DataTables_Table_0_length")

            # Select 객체 생성
            from selenium.webdriver.support.ui import Select
            select_obj = Select(select)

            # "All" 옵션 선택 (value="-1")
            select_obj.select_by_value("-1")

            self.logger.info("'Show All' 옵션 선택 완료")

        except Exception as e:
            self.logger.warning(f"'Show All' 설정 실패: {e}")

    def _parse_all_guidelines(self) -> List[Dict]:
        """
        현재 페이지의 모든 가이드라인 파싱

        Returns:
            파싱된 가이드라인 리스트
        """
        results = []

        try:
            # HTML 소스 가져오기
            html = self.get_page_source()
            soup = self.parse_html(html)

            # 테이블 찾기 (실제 클래스명 사용)
            table = soup.find('table', id='DataTables_Table_0')

            if not table:
                self.logger.warning("DataTable을 찾을 수 없음")
                return results

            # tbody의 모든 행 찾기
            tbody = table.find('tbody')
            if not tbody:
                self.logger.warning("tbody를 찾을 수 없음")
                return results

            rows = tbody.find_all('tr')
            self.logger.info(f"테이블에서 {len(rows)}개 행 발견")

            for idx, row in enumerate(rows):
                try:
                    cells = row.find_all('td')

                    if len(cells) < 3:
                        continue

                    # 첫 번째 셀 (Summary): 제목 및 링크
                    title_cell = cells[0]
                    title_link = title_cell.find('a')

                    if not title_link:
                        continue

                    title = title_link.get_text(strip=True)
                    href = title_link.get('href', '')

                    # 상대 URL을 절대 URL로 변환
                    if href.startswith('/'):
                        url = self.base_url + href
                    else:
                        url = href

                    # 세 번째 셀 (Issue Date): 날짜
                    date = cells[2].get_text(strip=True) if len(cells) > 2 else None

                    # 네 번째 셀 (FDA Organization): 기관
                    organization = cells[3].get_text(strip=True) if len(cells) > 3 else None

                    # 다섯 번째 셀 (Topic): 토픽 (숨겨져 있을 수 있음)
                    topic = cells[4].get_text(strip=True) if len(cells) > 4 else None

                    # 가이드라인 엔트리 생성
                    entry = self.create_guideline_entry(
                        title=title,
                        url=url,
                        published_date=date,
                        summary="",  # Summary 열에는 제목만 있음
                        topic=topic,
                        organization=organization
                    )

                    results.append(entry)

                except Exception as e:
                    self.logger.warning(f"행 {idx} 파싱 실패: {e}")
                    continue

        except Exception as e:
            self.logger.error(f"가이드라인 파싱 중 오류: {e}")
            import traceback
            self.logger.error(traceback.format_exc())

        return results

    def _remove_duplicates(self, results: List[Dict]) -> List[Dict]:
        """
        중복 제거 (URL 기준)

        Args:
            results: 결과 리스트

        Returns:
            중복 제거된 리스트
        """
        seen_urls = set()
        unique_results = []

        for result in results:
            url = result.get('url', '')

            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_results.append(result)

        return unique_results


# 테스트 코드
if __name__ == "__main__":
    import logging

    # 로깅 레벨 설정
    logging.basicConfig(level=logging.INFO)

    # 테스트 키워드
    test_keywords = ["cell therapy", "gene therapy"]

    print("=" * 60)
    print("FDA Scraper 테스트")
    print("=" * 60)

    # 스크래퍼 실행
    with FDAScraper(headless=False) as scraper:  # headless=False로 브라우저 확인
        results = scraper.scrape(keywords=test_keywords, max_results=10)

        print(f"\n총 {len(results)}개 수집")
        print("\n수집된 가이드라인:")
        print("-" * 60)

        for idx, result in enumerate(results, 1):
            print(f"\n{idx}. {result['title']}")
            print(f"   URL: {result['url']}")
            print(f"   날짜: {result.get('published_date', 'N/A')}")
            print(f"   토픽: {result.get('topic', 'N/A')}")
