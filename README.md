# 경영조직 회독

경영조직론 회독 앱(개인용). 앱 코드만 들어 있고, 교재 이미지와 기록은 사용자의 구글드라이브와 기기 안에만 저장된다.

- `index.html` 첫 화면: 드라이브 연결, 교재 묶음 넣기, 기록 옮기기
- `app.html` 회독 화면
- `js/core.js` 설정(클라이언트 ID, 편 목록), 기기 저장, 드라이브
- `js/shim.js` 회독 화면이 쓰는 저장·내려받기 기능
- `sw.js` 오프라인용

## 인사 앱(insa-hoedok)과 다른 점
- 저장 이름은 전부 jojik(IndexedDB jojik-hoedok, 캐시 jojik-content-v1·jojik-shell-vN, 키 jojik:, 기록 표식 jojik-hoedok). 같은 github.io 주소를 쓰므로 바꾸지 않는다.
- 목차 5단(①), 본문이 Ⅰ로 시작해도 답안으로 보지 않음, 「답안」 탭은 Ⅰ 단위 목차 연습, 짝수 쪽이 왼쪽.
- 묶음 zip은 경로가 jojik/ 으로 시작하는 것만 받는다. 편 키 r01~r04는 다시 쓰지 않는다.
- 앱 파일을 바꾸면 sw.js SHELL 숫자를 올린다. sw.js에 다른 캐시를 지우는 코드를 넣지 않는다.
