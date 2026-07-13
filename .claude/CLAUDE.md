# 세특 작성 멀티 에이전트 하네스

손글씨 활동지 이미지를 입력받아 세특(학교생활기록부 세부능력 및 특기사항) 초안을
자동 생성하는 4-에이전트 파이프라인 프로젝트입니다.

## 파이프라인 (입력 → 처리 → 검증 → 출력)

```
samples/ 활동지 → [1] transcriber → [2] drafter ⇄ [3] reviewer → [4] finalizer → outputs/세특_결과.xlsx
                                        (반려 시 피드백과 함께 최대 3회 재작성 루프)
```

## 트리거 문구

사용자가 아래와 같은 요청을 하면 **반드시 `setuk-orchestrator` 스킬을 로드**하여
그 절차대로 파이프라인을 실행한다.

- "세특 작업 시작해줘"
- "세특 만들어줘" / "세특 초안 생성해줘"
- "활동지 처리해줘"

## 실행 규칙

1. **에이전트를 단독으로 직접 호출하지 말 것.** 항상 setuk-orchestrator의 절차를 따라
   transcriber → drafter → reviewer → finalizer 순서로 실행한다.
   (사용자가 특정 단계만 명시적으로 요청한 경우는 예외)
2. 각 단계의 전환, 검증 통과/반려와 그 사유를 반드시 콘솔에 로그로 출력하여
   "입력 → 처리 → 검증 → 출력" 흐름이 눈에 보이게 한다. 로그 형식은 orchestrator 스킬 참조.
3. 중간 산출물은 모두 `outputs/`에 저장한다:
   `transcribed.json` → `draft.json` → `review_result.json` → `세특_결과.xlsx`/`.csv`
4. drafter와 reviewer는 반드시 `setuk-style-rules` 스킬의 동일한 규칙을 기준으로 삼는다.
5. reviewer가 반려한 학생은 피드백을 담아 drafter를 재호출하되, 학생별 최대 3회를
   초과하면 "미통과"로 표시하고 다음 학생으로 진행한다.
