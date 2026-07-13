#!/usr/bin/env python3
"""세특 초안 자동 판정 헬퍼 (분량·어미·금칙어).

사용법:
  python3 check_style.py <draft.json 경로>   # draft.json 전체 학생 판정
  python3 check_style.py --text "초안 텍스트"  # 단일 텍스트 판정

판정 항목 (기계 판정 가능한 항목만):
  1. 분량   : UTF-8 650바이트 이하
  2. 어미   : 모든 문장이 명사형(끝 글자 ㅁ받침) 종결, 서술형(~다/~요) 금지
  3. 금칙어 : 대학명·성적·개인정보 패턴

구조 흐름·도입 템플릿 중복·사실성(환각)은 reviewer 에이전트가 직접 판단한다.
"""
import json
import re
import sys

MAX_BYTES = 650

BANNED_PATTERNS = [
    (r"서울대|연세대|고려대|카이스트|포스텍|성균관대|한양대|의대|의예과|명문대", "특정 대학 언급"),
    (r"[0-9]\s*등급|석차|전교\s*[0-9]+\s*등", "성적·석차 언급"),
    (r"\d{6}\s*-\s*\d{7}", "주민등록번호 패턴"),
    (r"01[016789]-?\d{3,4}-?\d{4}", "전화번호 패턴"),
]

MIEUM_JONGSEONG = 16  # 종성 인덱스 16 = ㅁ


def ends_with_mieum(word: str) -> bool:
    """마지막 글자가 ㅁ받침 한글인지 (명사형 어미: 함/음/임/냄/밝힘 등)."""
    if not word:
        return False
    code = ord(word[-1])
    if not 0xAC00 <= code <= 0xD7A3:
        return False
    return (code - 0xAC00) % 28 == MIEUM_JONGSEONG


def check_text(text: str) -> dict:
    nbytes = len(text.encode("utf-8"))
    result = {"bytes": nbytes, "byte_ok": nbytes <= MAX_BYTES}

    bad_endings = []
    sentences = [s.strip() for s in text.replace("\n", " ").split(".") if s.strip()]
    for s in sentences:
        last_word = s.split()[-1] if s.split() else ""
        if not ends_with_mieum(last_word):
            bad_endings.append("…" + s[-20:] + ".")
    result["ending_ok"] = not bad_endings
    result["bad_endings"] = bad_endings

    banned_hits = []
    for pattern, label in BANNED_PATTERNS:
        m = re.search(pattern, text)
        if m:
            banned_hits.append(f"{label}: '{m.group()}'")
    result["banned_ok"] = not banned_hits
    result["banned_hits"] = banned_hits

    result["auto_pass"] = result["byte_ok"] and result["ending_ok"] and result["banned_ok"]
    return result


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--text":
        print(json.dumps(check_text(sys.argv[2]), ensure_ascii=False, indent=2))
        return

    path = sys.argv[1] if len(sys.argv) > 1 else "outputs/draft.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    results = []
    for student in data["students"]:
        r = {"name": student["name"], "attempt": student.get("attempt", 1)}
        r.update(check_text(student["draft"]))
        results.append(r)
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
