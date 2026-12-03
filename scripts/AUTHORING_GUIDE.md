# PRISM 매거진 제작 및 발간 가이드 (`AUTHORING_GUIDE.md`)

이 문서는 매주 수요일 Google Drive(`수학수업_아이디어`)에 수집되는 메모를 바탕으로 **격주 또는 월간 호(`vol-02`, `vol-03`...)**를 새로 제작해 추가하는 표준 절차를 정리합니다.

## 1. 발행 루틴 (주간 수집 → 월간/격주 발행)
1. **수요일 수집/초안 준비 (Antigravity 예약 자동화 활용 가능)**
   - 최신 `YYYY-MM-DD_수학수업_아이디어.md`에서 기사 후보(`[A-1]~[D-2]`)를 읽고 단원/난이도를 분류해 `drafts/`에 요약 브리프를 남깁니다.
2. **발간일(2주 또는 4주 간격) 호 구성 결정**
   - **Math Radar (2~3선)**: 가볍고 시각적인 통계·알고리즘·단신 소재를 선정해 각 1개 SVG 인포그래픽과 함께 수록합니다.
   - **Cover Story (1편)**: 교사가 가장 깊게 공부하고 싶은 핵심 주제를 골라 4~5장 롱폼 아티클로 집필합니다.
   - **Classroom Lens**: 수능·학사일정·수업 사례 단평 1편 + 확인 퀴즈 5문항을 구성합니다.
   - **Companion Guide**: 본편과 1:1 연결되는 4대 영역(① 교육과정 경계선 맵, ② 행간 손풀이 증명, ③ 5분 도입 발문 & 오개념 FAQ, ④ 세특 루브릭 + Python/GeoGebra 코드)을 `teacher-guide.json`에 작성합니다.
   - **Worksheet**: 학생용 A4 2~4쪽 활동지(`worksheet.json`)를 별도 구성합니다.

## 2. 수식·도표 품질 원칙
- **수치 검증 우선**: 본문·지도서·학습지에 들어가는 모든 수치, 교차점, 역행렬 계산은 Python 스크립트(`scripts/verify_and_plot_volXX.py`)로 먼저 assert 검증한 뒤 SVG를 생성합니다.
- **이미지 내 텍스트 금지**: `cover-volXX.png`와 `hero` 일러스트를 생성할 때는 이미지 안에 텍스트나 숫자를 넣지 않고 HTML/CSS 타이포그래피로 얹습니다.
- **동료 심사 전 주장 표기**: 원문의 신뢰도가 `검증 필요`인 항목은 반드시 본문과 배지에 `검증 필요 (동료 심사 전 주장 단계)`를 명시합니다.

## 3. 다중 권호 등록 및 검증 명령
새 호를 `data/issues/vol-XX/`에 추가하고 `data/catalog.json`에 등록합니다. `catalog.issues` 배열에서 새로 발간하는 호의 `"status"`를 `"published"`로 바꾸면 자동으로 메인 기본 호(최신호)로 노출되며, 이전 호는 상단 권호 셀렉터와 아카이브 권호 서가에서 언제든 전환 가능합니다. (아직 공개 전인 초안과 드라이브 원본은 `.gitignore`에 의해 제외되는 `drafts/` 폴더에만 보관하세요.)

아래 명령으로 무결성을 확인합니다:
```bash
python scripts/validate_issue.py
```
`VALIDATED OK`가 출력되면 `git add . && git commit && git push`로 GitHub Pages에 반영합니다.
