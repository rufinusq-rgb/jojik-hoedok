# 시험 (/home/claude 에서 python3 -m http.server 8765 --bind 127.0.0.1)
- isolation_test.py: 인사 앱과 같은 브라우저에서 번갈아·동시에·오프라인으로 열어 기록·교재가 안 섞이는지
- full_test.py: 교재 4편 전체, 실제 마우스로 빈칸·핵심·형광펜, 새로고침, 갑자기 꺼짐, 줄어듦 경고, 먼 쪽 그리기, 검색, 목차 숫자, 속도
- two_device_test.py / two_device_memo_test.py: 두 기기(가짜 드라이브). bf_test.py: 드라이브 보관
- fig_test.py: 그림·표 모음(추가 파일 fig1~fig8, 경조_그림모음.zip), 내 그림으로 바꾸기·되돌리기, 기록 보존
- fig_two_device_test.py: 바꾼 그림이 두 기기 사이에서 오가고, 양쪽에서 따로 바꿔도 남는지
