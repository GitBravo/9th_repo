---
name: setuk-excel-export
description: 검증이 끝난 세특 초안을 outputs/세특_결과.xlsx 및 .csv로 내보내는 스킬. finalizer가 파이프라인 4단계에서 사용한다.
---

# 세특 결과 엑셀 내보내기

`outputs/draft.json`(최종 초안)과 `outputs/review_result.json`(최종 판정)을 병합해
교사가 바로 쓸 수 있는 표 형태의 xlsx/csv를 생성한다.

## 사용법

```bash
python3 .claude/skills/setuk-excel-export/scripts/export_excel.py \
  outputs/draft.json outputs/review_result.json outputs
```

인자: `<draft.json> <review_result.json> <출력 디렉토리>` (생략 시 위 기본값)

## 출력 파일

| 파일 | 비고 |
|------|------|
| `outputs/세특_결과.xlsx` | openpyxl 필요. 헤더 굵게, 세특 컬럼 줄바꿈, 열 너비 조정 |
| `outputs/세특_결과.csv` | UTF-8 BOM(utf-8-sig) — 한글 엑셀에서 바로 열림 |

컬럼: `연번 | 학생명 | 세부능력 및 특기사항 | 바이트 | 검증 상태`

- 검증 상태: 통과 시 `통과`, 미통과 시 `미통과(사유 요약)` — 미통과 학생도
  마지막 초안을 싣는다 (교사가 직접 수정할 수 있도록).
- openpyxl이 없으면 xlsx는 생략하고 csv만 생성하며, 그 사실을 stdout에 알린다.
  설치: `python3 -m pip install --user openpyxl`
