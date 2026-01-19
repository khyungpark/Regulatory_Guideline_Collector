#!/usr/bin/env python3
"""
Base Scraper - 모든 규제 기관 스크래퍼의 기본 클래스

이 클래스는 Selenium WebDriver 설정, 에러 핸들링, 재시도 로직, 로깅 등
공통 기능을 제공합니다.

각 규제 기관 스크래퍼는 이 클래스를 상속받아 scrape() 메서드를 구현합니다.
"""

import logging
import time
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Optional

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import (
        TimeoutException,
        NoSuchElementException,
        WebDriverException
    )
    from webdriver_manager.chrome import ChromeDriverManager
except ImportError as e:
    raise ImportError(
        f"필요한 모듈을 import할 수 없습니다: {e}\n"
        "다음 명령어를 실행하세요: pip install selenium webdriver-manager"
    )

try:
    from bs4 import BeautifulSoup
except ImportError:
    raise ImportError(
        "BeautifulSoup이 설치되어 있지 않습니다.\n"
        "다음 명령어를 실행하세요: pip install beautifulsoup4"
    )


class BaseScraper(ABC):
    """
    규제 기관 웹사이트 스크래퍼의 기본 클래스

    Attributes:
        agency_name (str): 규제 기관 이름 (예: "FDA", "EMA")
        base_url (str): 기관 웹사이트 기본 URL
        driver (webdriver.Chrome): Selenium WebDriver 인스턴스
        logger (logging.Logger): 로거 인스턴스
        max_retries (int): 재시도 최대 횟수
        retry_delay (int): 재시도 대기 시간 (초)
    """

    def __init__(
        self,
        agency_name: str,
        base_url: str,
        headless: bool = True,
        max_retries: int = 3,
        retry_delay: int = 2,
        timeout: int = 30
    ):
        """
        Args:
            agency_name: 규제 기관 이름
            base_url: 기관 웹사이트 기본 URL
            headless: 헤드리스 모드 활성화 여부
            max_retries: 재시도 최대 횟수
            retry_delay: 재시도 대기 시간 (초)
            timeout: 페이지 로딩 타임아웃 (초)
        """
        self.agency_name = agency_name
        self.base_url = base_url
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.timeout = timeout

        # 로거 설정
        self.logger = self._setup_logger()

        # WebDriver 초기화
        self.driver = self._setup_driver(headless)

        self.logger.info(f"{agency_name} 스크래퍼 초기화 완료")

    def _setup_logger(self) -> logging.Logger:
        """로거 설정"""
        logger = logging.getLogger(f"regulatory_collector.{self.agency_name}")

        if not logger.handlers:
            logger.setLevel(logging.INFO)

            # 콘솔 핸들러
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)

            # 포맷터
            formatter = logging.Formatter(
                f'%(asctime)s - {self.agency_name} - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            console_handler.setFormatter(formatter)

            logger.addHandler(console_handler)

        return logger

    def _setup_driver(self, headless: bool) -> webdriver.Chrome:
        """
        Chrome WebDriver 설정 및 초기화

        Args:
            headless: 헤드리스 모드 활성화 여부

        Returns:
            설정된 WebDriver 인스턴스
        """
        options = Options()

        if headless:
            options.add_argument('--headless')
            options.add_argument('--disable-gpu')

        # 안정성 향상 옵션
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')

        # User-Agent 설정 (일반 브라우저처럼 보이도록)
        options.add_argument(
            'user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
            'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )

        # 로그 레벨 설정
        options.add_argument('--log-level=3')  # 에러만 표시

        try:
            # ChromeDriver 설치 및 경로 수정
            import os
            driver_path = ChromeDriverManager().install()

            # 경로가 올바른 실행 파일을 가리키도록 수정
            driver_dir = os.path.dirname(driver_path)
            actual_driver = os.path.join(driver_dir, 'chromedriver')

            if os.path.exists(actual_driver):
                driver_path = actual_driver

            service = Service(driver_path)
            driver = webdriver.Chrome(service=service, options=options)
            driver.set_page_load_timeout(self.timeout)

            self.logger.info("WebDriver 초기화 완료")
            return driver

        except Exception as e:
            self.logger.error(f"WebDriver 초기화 실패: {e}")
            raise Exception(f"ChromeDriver 초기화 실패: {str(e)}")

    def _retry_on_error(self, func, *args, **kwargs):
        """
        에러 발생 시 재시도 로직

        Args:
            func: 실행할 함수
            *args: 함수 인자
            **kwargs: 함수 키워드 인자

        Returns:
            함수 실행 결과

        Raises:
            마지막 시도에서 발생한 예외
        """
        last_error = None

        for attempt in range(1, self.max_retries + 1):
            try:
                return func(*args, **kwargs)
            except (TimeoutException, WebDriverException) as e:
                last_error = e
                self.logger.warning(
                    f"시도 {attempt}/{self.max_retries} 실패: {str(e)}"
                )

                if attempt < self.max_retries:
                    delay = self.retry_delay * attempt  # Exponential backoff
                    self.logger.info(f"{delay}초 후 재시도...")
                    time.sleep(delay)
                else:
                    self.logger.error(f"모든 재시도 실패: {str(e)}")
                    raise last_error

        raise last_error

    def load_page(self, url: str) -> bool:
        """
        페이지 로드

        Args:
            url: 로드할 URL

        Returns:
            로딩 성공 여부
        """
        try:
            self.logger.info(f"페이지 로딩 중: {url}")
            self._retry_on_error(self.driver.get, url)
            time.sleep(2)  # 페이지 안정화 대기
            self.logger.info("페이지 로딩 완료")
            return True

        except Exception as e:
            self.logger.error(f"페이지 로딩 실패: {e}")
            return False

    def wait_for_element(
        self,
        by: By,
        value: str,
        timeout: Optional[int] = None
    ) -> bool:
        """
        특정 요소가 나타날 때까지 대기

        Args:
            by: 검색 방법 (By.ID, By.CSS_SELECTOR 등)
            value: 검색 값
            timeout: 대기 시간 (기본값: self.timeout)

        Returns:
            요소 발견 여부
        """
        timeout = timeout or self.timeout

        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            self.logger.debug(f"요소 발견: {value}")
            return True

        except TimeoutException:
            self.logger.warning(f"요소 타임아웃: {value}")
            return False

    def get_page_source(self) -> str:
        """
        현재 페이지의 HTML 소스 반환

        Returns:
            HTML 소스 코드
        """
        return self.driver.page_source

    def parse_html(self, html: str) -> BeautifulSoup:
        """
        HTML을 BeautifulSoup 객체로 파싱

        Args:
            html: HTML 문자열

        Returns:
            BeautifulSoup 객체
        """
        return BeautifulSoup(html, 'lxml')

    def create_guideline_entry(
        self,
        title: str,
        url: str,
        published_date: Optional[str] = None,
        summary: Optional[str] = None,
        **kwargs
    ) -> Dict:
        """
        가이드라인 데이터 엔트리 생성

        Args:
            title: 문서 제목
            url: 문서 URL
            published_date: 발행일 (YYYY-MM-DD)
            summary: 요약
            **kwargs: 추가 필드

        Returns:
            가이드라인 데이터 딕셔너리
        """
        entry = {
            "agency": self.agency_name,
            "title": title.strip() if title else "",
            "url": url.strip() if url else "",
            "published_date": published_date,
            "summary": summary.strip() if summary else "",
            "collected_at": datetime.now().isoformat()
        }

        # 추가 필드 병합
        entry.update(kwargs)

        return entry

    @abstractmethod
    def scrape(self, keywords: List[str], max_results: int = 50) -> List[Dict]:
        """
        가이드라인 검색 및 수집 (서브클래스에서 구현)

        Args:
            keywords: 검색 키워드 리스트
            max_results: 최대 수집 개수

        Returns:
            수집된 가이드라인 리스트
        """
        raise NotImplementedError("서브클래스에서 scrape() 메서드를 구현해야 합니다")

    def close(self):
        """WebDriver 종료"""
        if self.driver:
            self.logger.info("WebDriver 종료 중...")
            self.driver.quit()
            self.logger.info("WebDriver 종료 완료")

    def __enter__(self):
        """Context manager 진입"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager 종료"""
        self.close()
