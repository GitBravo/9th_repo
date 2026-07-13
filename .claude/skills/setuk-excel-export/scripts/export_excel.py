#!/usr/bin/env python3
"""검증이 끝난 세특 초안을 xlsx/csv로 내보낸다.

사용법:
  python3 export_excel.py <draft.json> <review_result.json> <출력 디렉토리>
  (인자 생략 시 outputs/draft.json outputs/review_result.json outputs)

openpyxl 미설치 시 xlsx는 생략하고 csv만 생성한다.
"""
import csv
import json
import os
import sys

HEADER = ["연번", "학생명", "세부능력 및 특기사항", "바이트", "검증 상태"]


def build_rows(draft_path: str, review_path: str) -> list:
    with open(draft_path, encoding="utf-8") as f:
        drafts = json.load(f)["students"]
    with open(review_path, encoding="utf-8") as f:
        reviews = {r["name"]: r for r in json.load(f)["students"]}

    rows = []
    for i, student in enumerate(drafts, 1):
        review = reviews.get(student["name"], {})
        if review.get("verdict") == "pass":
            status = "통과"
        else:
            reason = (review.get("feedback") or "판정 없음")[:40]
            status = f"미통과({reason})"
        draft = student["draft"]
        rows.append([i, student["name"], draft, len(draft.encode("utf-8")), status])
    return rows


def write_csv(rows: list, outdir: str) -> str:
    path = os.path.join(outdir, "세특_결과.csv")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(HEADER)
        writer.writerows(rows)
    return path


def write_xlsx(rows: list, outdir: str) -> str:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font

    wb = Workbook()
    ws = wb.active
    ws.title = "세특"
    ws.append(HEADER)
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for row in rows:
        ws.append(row)
    for col, width in zip("ABCDE", [6, 12, 90, 8, 30]):
        ws.column_dimensions[col].width = width
    for row in ws.iter_rows(min_row=2):
        row[2].alignment = Alignment(wrap_text=True, vertical="top")

    path = os.path.join(outdir, "세특_결과.xlsx")
    wb.save(path)
    return path


def main():
    draft_path = sys.argv[1] if len(sys.argv) > 1 else "outputs/draft.json"
    review_path = sys.argv[2] if len(sys.argv) > 2 else "outputs/review_result.json"
    outdir = sys.argv[3] if len(sys.argv) > 3 else "outputs"
    os.makedirs(outdir, exist_ok=True)

    rows = build_rows(draft_path, review_path)
    print(f"CSV 저장: {write_csv(rows, outdir)}")
    try:
        print(f"XLSX 저장: {write_xlsx(rows, outdir)}")
    except ImportError:
        print("openpyxl 미설치: xlsx 생략, csv만 생성함 "
              "(설치: python3 -m pip install --user openpyxl)")
    passed = sum(1 for r in rows if r[4] == "통과")
    print(f"통과 {passed}명 / 미통과 {len(rows) - passed}명")


if __name__ == "__main__":
    main()
