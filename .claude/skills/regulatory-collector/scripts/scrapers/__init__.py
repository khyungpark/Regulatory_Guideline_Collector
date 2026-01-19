"""Regulatory Guideline Collector - Scrapers Package"""

from .base_scraper import BaseScraper
from .fda_scraper import FDAScraper

__all__ = ['BaseScraper', 'FDAScraper']
