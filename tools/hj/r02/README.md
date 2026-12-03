# 2회차(r02) 도구

2회차 교재 PDF(36~53쪽)는 기울기 보정본이라 글자층이 없고 쪽 크기가 515×740 안팎이다.

1. `norm.py <PDF> norm.pdf ocr` — 쪽을 595×841에 맞추고 300dpi 그림을 만든다.
2. 그림마다 `tesseract pNN.png pNN -l kor --dpi 300 -c textonly_pdf=1 pdf`를 실행해 글자층 PDF를 만든다. `-c hocr_char_boxes=1 hocr`로는 글자 상자를 만든다.
3. `fix54.py` — 글자층을 쪽 그림 위에 얹는다. 원래 글자층이 있는 쪽(54쪽)은 그대로 둔다.
4. `build.py`(tools/round) → `heads_r02.py`(목차: 쪽 그림을 보고 적은 제목·단계, 위치는 그림의 잉크 줄) → `stats_hj.py` → `skips_r02.py`(판례 상자: 민트 바탕색으로 찾고 「판례」 줄마다 나눔).
5. 빈칸은 hOCR 글자 상자(`hocr.py`)로 만든다. PDF 글자층(glyphless 글꼴)의 글자 폭은 부정확해서 쓰지 않는다.

복습시험 정답·리마인드·강사 메모·조문 연상법은 강의 내용이라 저장소에 넣지 않는다(묶음과 프로젝트 문서에만).
