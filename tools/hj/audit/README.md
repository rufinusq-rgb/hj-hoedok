# 최종 검수 도구 (12-26)
- audit.py: 전 회차 묶음 자동 점검(쪽 이어짐, 빈칸 상자 범위·겹침, 목차 순서, 위치 범위, 판 번호)
- ocrimg.py: 묶음 쪽 그림을 2배로 키워 tesseract로 줄 단위 재인식
- linecrop.py: search 줄을 쪽 그림 조각과 나란히 보여 줌(눈 대조용)
- fixsearch.py / r02fix.py: 고친 줄 글자를 search에 반영(고친 글자 목록 json은 교재 본문이라 저장소에 넣지 않음)

## 전 쪽 검수 (12-26 오후)
- cover.py: 쪽 그림 잉크 줄 vs search 줄 상자(빠진 줄·잘린 줄)
- tessall.py + tcmp.py: 전 쪽 tesseract 재인식과 search 글자 비교(줄 묶어 비교, 페이지 어디에도 없는 글자만 남김)
- headcand.py / teal.py / headaud.py: 제목 모양 줄·청록 네모·교재 목차 쪽과 heads 대조, 번호 이어짐 검사
- addhead2.py: 빠진 목차를 search 줄 위치로 묶음에 더함
- sheet.py: 의심 줄 크롭 모음 그림
