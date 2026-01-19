#!/usr/bin/env python3
"""
Excel 출력 시스템

수집된 가이드라인 데이터를 Excel 파일로 생성합니다.

출력 형식:
- Sheet 1 (Summary): 수집 요약 및 통계
- Sheet 2 (Guidelines): 상세 가이드라인 목록
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional

try:
    import pandas as pd
    from openpyxl import load_workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
except ImportError:
    raise ImportError(
        "필요한 패키지가 설치되어 있지 않습니다.\n"
        "다음 명령어를 실행하세요: pip install pandas openpyxl"
    )


class ExcelExporter:
    """
    규제 가이드라인 Excel 출력기

    수집된 데이터를 Excel 파일로 저장합니다.
    """

    def __init__(self, output_dir: Optional[Path] = None):
        """
        Args:
            output_dir: 출력 디렉토리 (기본: outputs/excel/)
        """
        if output_dir is None:
            # 프로젝트 루트의 outputs/excel/ 사용
            script_dir = Path(__file__).parent
            skill_dir = script_dir.parent.parent
            project_root = skill_dir.parent
            output_dir = project_root / "outputs" / "excel"

        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # 로거 설정
        self.logger = logging.getLogger("regulatory_collector.exporter")
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - Exporter - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

        self.logger.info(f"Excel 출력 디렉토리: {self.output_dir}")

    def export(
        self,
        guidelines: List[Dict],
        filename: Optional[str] = None
    ) -> Path:
        """
        가이드라인을 Excel 파일로 출력

        Args:
            guidelines: 가이드라인 리스트
            filename: 파일명 (기본: regulatory_guidelines_YYYYMMDD.xlsx)

        Returns:
            생성된 파일 경로
        """
        if not guidelines:
            self.logger.warning("출력할 데이터가 없습니다")
            return None

        # 파일명 생성
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d")
            filename = f"regulatory_guidelines_{timestamp}.xlsx"

        output_path = self.output_dir / filename

        self.logger.info(f"Excel 파일 생성 중: {output_path}")

        try:
            # Excel Writer 생성
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                # Sheet 1: Summary
                self._write_summary_sheet(writer, guidelines)

                # Sheet 2: Guidelines
                self._write_guidelines_sheet(writer, guidelines)

            # 스타일 적용
            self._apply_formatting(output_path)

            self.logger.info(f"Excel 파일 생성 완료: {output_path}")

            return output_path

        except Exception as e:
            self.logger.error(f"Excel 파일 생성 실패: {e}")
            raise

    def _write_summary_sheet(self, writer, guidelines: List[Dict]):
        """요약 시트 작성"""
        self.logger.info("Summary 시트 작성 중...")

        # 기본 통계
        total_count = len(guidelines)

        # 기관별 통계
        agency_stats = {}
        for g in guidelines:
            agency = g.get('agency', 'Unknown')
            agency_stats[agency] = agency_stats.get(agency, 0) + 1

        # 카테고리별 통계
        category_stats = {}
        for g in guidelines:
            category = g.get('category_name', g.get('category', 'Unknown'))
            category_stats[category] = category_stats.get(category, 0) + 1

        # 수집 시간
        collected_at = guidelines[0].get('collected_at', '') if guidelines else ''
        if collected_at:
            try:
                dt = datetime.fromisoformat(collected_at.replace('Z', '+00:00'))
                collected_date = dt.strftime('%Y-%m-%d %H:%M')
            except:
                collected_date = collected_at
        else:
            collected_date = datetime.now().strftime('%Y-%m-%d %H:%M')

        # 데이터 프레임 생성
        summary_data = {
            '항목': [
                '수집 일시',
                '총 수집 개수',
                '',
                '=== 기관별 통계 ===',
            ],
            '값': [
                collected_date,
                total_count,
                '',
                '',
            ]
        }

        # 기관별 통계 추가
        for agency, count in sorted(agency_stats.items()):
            summary_data['항목'].append(f'  {agency}')
            summary_data['값'].append(count)

        summary_data['항목'].append('')
        summary_data['값'].append('')
        summary_data['항목'].append('=== 카테고리별 통계 ===')
        summary_data['값'].append('')

        # 카테고리별 통계 추가
        for category, count in sorted(category_stats.items(), key=lambda x: x[1], reverse=True):
            summary_data['항목'].append(f'  {category}')
            summary_data['값'].append(count)

        df_summary = pd.DataFrame(summary_data)

        # 시트에 쓰기
        df_summary.to_excel(writer, sheet_name='Summary', index=False)

    def _write_guidelines_sheet(self, writer, guidelines: List[Dict]):
        """가이드라인 상세 시트 작성"""
        self.logger.info("Guidelines 시트 작성 중...")

        # 데이터 프레임용 데이터 준비
        data = []

        for g in guidelines:
            row = {
                'Agency': g.get('agency', ''),
                'Title': g.get('title', ''),
                'Title (KR)': g.get('title_kr', ''),
                'Category': g.get('category_name', g.get('category', '')),
                'Confidence': g.get('confidence', ''),
                'Published Date': g.get('published_date', ''),
                'URL': g.get('url', ''),
                'Summary': g.get('summary', ''),
                'Summary (KR)': g.get('summary_kr', ''),
                'Topic': g.get('topic', ''),
                'Reasoning': g.get('reasoning', ''),
                'Collected At': g.get('collected_at', '')
            }
            data.append(row)

        df_guidelines = pd.DataFrame(data)

        # 시트에 쓰기
        df_guidelines.to_excel(writer, sheet_name='Guidelines', index=False)

    def _apply_formatting(self, file_path: Path):
        """Excel 파일에 서식 적용"""
        self.logger.info("서식 적용 중...")

        try:
            wb = load_workbook(file_path)

            # Summary 시트 서식
            if 'Summary' in wb.sheetnames:
                ws = wb['Summary']
                self._format_summary_sheet(ws)

            # Guidelines 시트 서식
            if 'Guidelines' in wb.sheetnames:
                ws = wb['Guidelines']
                self._format_guidelines_sheet(ws)

            wb.save(file_path)

        except Exception as e:
            self.logger.warning(f"서식 적용 실패 (데이터는 정상): {e}")

    def _format_summary_sheet(self, ws):
        """Summary 시트 서식"""
        # 헤더 스타일
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=12)

        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')

        # 열 너비 조정
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 20

        # 섹션 헤더 스타일 (=== 로 시작하는 행)
        section_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
        section_font = Font(bold=True, size=11)

        for row in ws.iter_rows(min_row=2):
            cell = row[0]
            if cell.value and str(cell.value).startswith('==='):
                cell.fill = section_fill
                cell.font = section_font

    def _format_guidelines_sheet(self, ws):
        """Guidelines 시트 서식"""
        # 헤더 스타일
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=11)
        header_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_alignment

        # 열 너비 조정
        column_widths = {
            'A': 10,   # Agency
            'B': 50,   # Title
            'C': 50,   # Title (KR)
            'D': 20,   # Category
            'E': 12,   # Confidence
            'F': 15,   # Published Date
            'G': 40,   # URL
            'H': 50,   # Summary
            'I': 50,   # Summary (KR)
            'J': 20,   # Topic
            'K': 30,   # Reasoning
            'L': 20    # Collected At
        }

        for col, width in column_widths.items():
            ws.column_dimensions[col].width = width

        # 데이터 행 스타일
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(vertical='top', wrap_text=True)

                # URL 열은 파란색 링크 스타일
                if cell.column_letter == 'G' and cell.value:
                    cell.font = Font(color="0563C1", underline="single")

        # 행 높이 자동 조정 (최소 30)
        for row in ws.iter_rows(min_row=2):
            ws.row_dimensions[row[0].row].height = 40

        # 틀 고정 (헤더 행)
        ws.freeze_panes = 'A2'

        # 필터 추가
        ws.auto_filter.ref = ws.dimensions


# 테스트 코드
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    # 테스트 데이터
    test_guidelines = [
        {
            "agency": "FDA",
            "title": "Chemistry, Manufacturing, and Control (CMC) Information for Human Gene Therapy INDs",
            "title_kr": "인간 유전자 치료 IND를 위한 화학, 제조 및 관리(CMC) 정보",
            "url": "https://www.fda.gov/example1",
            "published_date": "2020-01-15",
            "summary": "This guidance provides recommendations for CMC information.",
            "summary_kr": "이 가이던스는 CMC 정보에 대한 권장사항을 제공합니다.",
            "category": "cmc_quality",
            "category_name": "품질관리 (CMC)",
            "confidence": 0.95,
            "reasoning": "제조 및 품질관리 관련 내용",
            "topic": "Gene Therapy",
            "collected_at": "2026-01-17T10:00:00Z"
        },
        {
            "agency": "FDA",
            "title": "Considerations for the Design of Early-Phase Clinical Trials",
            "title_kr": "초기 단계 임상시험 설계 시 고려사항",
            "url": "https://www.fda.gov/example2",
            "published_date": "2021-03-20",
            "summary": "This guidance addresses clinical trial design.",
            "summary_kr": "이 가이던스는 임상시험 설계를 다룹니다.",
            "category": "clinical_trials",
            "category_name": "임상시험 관련",
            "confidence": 0.92,
            "reasoning": "임상시험 설계 관련",
            "topic": "Cell Therapy",
            "collected_at": "2026-01-17T10:00:00Z"
        },
        {
            "agency": "EMA",
            "title": "Guideline on quality, non-clinical and clinical aspects of ATMPs",
            "title_kr": "ATMP의 품질, 비임상 및 임상 측면에 대한 가이드라인",
            "url": "https://www.ema.europa.eu/example3",
            "published_date": "2019-11-10",
            "summary": "This guideline addresses ATMP requirements.",
            "summary_kr": "이 가이드라인은 ATMP 요구사항을 다룹니다.",
            "category": "non_clinical",
            "category_name": "비임상시험 관련",
            "confidence": 0.88,
            "reasoning": "비임상시험 포함",
            "topic": "ATMP",
            "collected_at": "2026-01-17T10:00:00Z"
        }
    ]

    print("=" * 60)
    print("Excel Exporter 테스트")
    print("=" * 60)

    try:
        exporter = ExcelExporter()

        output_path = exporter.export(test_guidelines, filename="test_output.xlsx")

        print(f"\n✅ Excel 파일 생성 완료!")
        print(f"파일 위치: {output_path}")
        print(f"\n다음 명령어로 열기:")
        print(f"  open {output_path}")

    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
