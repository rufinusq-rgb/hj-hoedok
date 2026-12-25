# 최종 검수 도구 (12-26)
- audit.py: 전 회차 묶음 자동 점검(쪽 이어짐, 빈칸 상자 범위·겹침, 목차 순서, 위치 범위, 판 번호)
- ocrimg.py: 묶음 쪽 그림을 2배로 키워 tesseract로 줄 단위 재인식
- linecrop.py: search 줄을 쪽 그림 조각과 나란히 보여 줌(눈 대조용)
- fixsearch.py / r02fix.py: 고친 줄 글자를 search에 반영(고친 글자 목록 json은 교재 본문이라 저장소에 넣지 않음)
