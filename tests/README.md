# 시험 스크립트 (교재 데이터는 저장소에 없음)

- 필요: playwright(python), /usr/bin/google-chrome, `python3 -m http.server 8765 --bind 127.0.0.1` 을 /home/claude 에서 실행 (저장소는 /home/claude/hj-hoedok).
- 시험용 묶음 /home/claude/test/test_r01.zip 이 있어야 함: data/r01.json, data/r01_words.json(아티팩트 2b25e2df… 의 파일에서 가져옴), pages/r01/pNN.jpg(빈 그림이어도 됨), backup.json({app,v,round,saved,user,notes}).
- 교재 이미지·기록은 저작권·개인정보라 이 공개 저장소에 올리지 않는다.
- full_test.py: 숨긴 기능, 두문자 만들기·탭·글자/줄/주제 고치기·퀴즈, 메모, 틀린 빈칸 단원, 새로고침 뒤 내 빈칸 보존.
- pen_scroll_test.py: 두문자 만들기 중 펜 끌기 = 화면 넘김.
- dm_range_check.py: 두문자 설명 범위 규칙을 실제 OCR 줄에 돌려 보기.
- mig_test.py: 책 순서 정렬과 저장 번호(sk) 시험. test_mig.zip(1편 + 옛 번호 p57·p79로 저장된 2편 메모), 교재_r02.zip, 가짜 test_r11.zip·test_r03.zip(2편 데이터의 쪽 번호만 바꾼 것)이 필요. 11편을 먼저 넣고 3편을 나중에 넣어도 메모·빈칸·이미지 교체가 제 쪽에 남는지 확인.
- two_device_test.py: 태블릿·PC 번갈아 쓰기. 두 브라우저가 가짜 드라이브(파이썬 dict)를 같이 쓴다. A) PC 빈칸이 태블릿 앱으로 돌아오면(focus) 자동으로 받아짐 B) 양쪽에 안 올라간 작업이 있을 때 덮어쓰지 않고 받아 온 뒤 내 빈칸이 합쳐지고, 충돌보관 파일이 남음. 드라이브 최신본에 양쪽 빈칸이 모두 있어야 함.
- two_device_memo_test.py: 두 기기 메모·펜 합치기. 양쪽에서 쓴 메모는 둘 다 남고, PC에서 지운 메모(mdel 묘비)는 지워진 채, 태블릿에서 그은 펜 선(sT가 더 나중)은 남는지.
- two_device_loop_test.py: 두 기기가 동시에 열려 있을 때. 가만히 있는 기기는 새로 열리지 않음, 돌아오면 한 번만 받음, 둘 다 계속 저장하면 몇 번 뒤 「⚠ 다른 기기 새 기록 있음 · 눌러서 받기」로 멈춤.
- dm_kind_test.py: 두문자 두 종류(강사/내 두문자 own:1). 만들기 버튼 둘, 종류 바꾸기, 새로고침 뒤 유지, 내 두문자만 4개 지워도 드라이브 저장 멈춤.
- img_sync_test.py: 바꿔 넣은 교재 그림의 드라이브 보관·받아 오기, 그림이 없는 기기에서 원래 그림 + 목차 띠(가짜 드라이브). test_r05rec.zip 필요.
- patch_test.py: 쪽지시험 추가 파일 넣기(교재·기록·바꾼 그림 그대로), 기존 편 문항에 거는 빈칸(qr), 드라이브 보관·다른 기기 받기. 필요: test_r05rec.zip, 쪽지_qtest.zip(tests/mkpatch_test.py로 만듦).
- gichul_test.py: 1~12회차 묶음 + 사례과제 1·2 + 기출문제.zip(쪽지시험 추가 파일 gichul)을 넣고 사례·기출 목록·갈래 고르기, 기출 문항 답 보기(쟁점 → 교재 목차 이동), 목차 「기N」 표 → 그 목차가 나온 기출 목록, 백지 목차 연습(펜 쓰기 → 정답 보기 → ○△✕ 기록 U.bres)을 확인. 묶음 경로는 /home/claude/work/… (저장소에 없음).
