# r07(새 판)·r08·r09 도구

- heads89.py: 목차 제목·단계·y(pt) 목록 → 쪽 그림 잉크 줄로 상자 (r0405/heads45.py 사용). 제3장 제목은 글자층 bbox로 따로 더함.
- hcand.py, hbig.py: 제목 후보 줄 뽑기(번호 모양 / 큰 글자).
- stats89.py: stats_hj 결과 거르기(법명 추정은 맥락 맞는 것만).
- ocrfill.py: 글자층 없는 쪽(9.pdf 287~289쪽)을 tesseract kor로 읽어 stage1.json search·rNN_words.json 채움.
- 빈칸: r0607/pdfblanks.py. 빈칸 정답·리마인드는 강의 내용이라 저장소에 없음.
