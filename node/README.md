# 기본적인 node 언어 공부 폴더
- 규칙 - 
1. 모든 코드는 복붙 안됨
2. 처음 코드를 짠다고 생각을 하고 순서를 고려하면서 코드 작성
3. 제미나이에서 알려준 코드 설명 말고 내말로 풀어서 코드 분석
4. 하루에 하나정도는 작성을 해보기


# 터미널 코드
- 실행: node {파일 이름}.js
- 중지: ctrl + C


### 문법 작성 리스트

### ServerOpenCode
**코드 설명**
Node.js의 기본 내장 모듈인 `http`를 사용하여 가장 기초적인 웹 서버를 띄우고 포트를 열어 통신을 대기하는 실습입니다.

**사용된 문법**
* **모듈 호출 및 서버 생성:** `require('http')`, `http.createServer()`
* **서버 실행:** `server.listen()`

**결과물 및 이해**
* 백엔드 서버가 특정 포트(예: 3000)를 점유하고 클라이언트의 HTTP 요청을 기다리는 '대기 상태'의 기본 생명주기를 이해했습니다.

---

### URLPagecode
**코드 설명**
클라이언트가 요청한 URL 경로(Path)를 파악하여, 접속한 주소에 따라 각각 다른 문자열을 응답으로 내려주는 라우팅(Routing) 기초 실습입니다.

**사용된 문법**
* **요청 정보 확인:** `req.url`
* **조건문 분기:** `if (req.url === '...')`
* **응답 헤더 및 종료:** `res.setHeader()`, `res.end()`

**결과물 및 이해**
* `/`, `/about` 등 주소에 따라 서버가 다른 동작(데이터 반환)을 하도록 제어하는 API 창구 분리의 원리를 파악했습니다.

---

### HtmlServer
**코드 설명**
자바스크립트 코드 내부에 HTML을 하드코딩하지 않고, 외부에 작성된 `index.html` 파일을 서버가 읽어서 클라이언트에게 제공하는 실습입니다.

**사용된 문법**
* **파일 시스템 모듈:** `require('fs')`, `fs.readFile()`
* **HTML 응답 처리:** `res.writeHead(200, {'Content-Type': 'text/html; charset=utf-8'})`

**결과물 및 이해**
* 정적 파일(HTML 문서)을 서버가 로드하여 브라우저에 렌더링할 수 있도록 전달하는 파일 서빙(File Serving) 메커니즘을 이해했습니다.

---

### JsonFileServer
**코드 설명**
`data.json`이라는 외부 데이터 파일을 읽어와 웹 프론트엔드가 앱이나 웹 화면을 그릴 때 활용할 수 있도록 JSON API 형태로 데이터를 제공하는 실습입니다.

**사용된 문법**
* **JSON 포맷팅:** `JSON.stringify()`
* **JSON 응답 처리:** `res.setHeader('Content-Type', 'application/json')`

**결과물 및 이해**
* 현대 백엔드와 프론트엔드 간의 표준 데이터 교환 규격인 JSON 포맷의 구조와 네트워크 통신 방식을 학습했습니다.

---

### QueryServer & RouteServer
**코드 설명**
요청 URL 뒤에 붙는 쿼리스트링(`?key=value`)을 파싱하여 동적인 데이터를 처리하고, 다중 라우팅 구조를 심화하는 실습입니다.

**사용된 문법**
* **URL 객체 활용:** `new URL(req.url, 'http://localhost')`
* **쿼리 파라미터 추출:** `searchParams.get()`

**결과물 및 이해**
* 클라이언트가 서버로 전달하는 부가 정보(검색어, 필터 조건 등)를 백엔드에서 안전하게 추출하고 변수화하여 활용하는 방법을 습득했습니다.

---

### sqlServer
**코드 설명**
Node.js 서버와 TiDB 클라우드 데이터베이스를 최초로 연동하여, 실제 DB에 저장된 유저 데이터를 조회(SELECT)해 프론트엔드로 전달하는 실습입니다.

**사용된 문법**
* **DB 연동 및 환경변수:** `require('mysql2')`, `require('dotenv').config()`
* **연결 및 쿼리 실행:** `mysql.createConnection()`, `db.query()`

**결과물 및 이해**
* `.env` 파일을 통한 민감 정보(DB 주소, 비밀번호 등) 격리 방법을 배우고, 쿼리 결과를 JSON 형태로 변환해 반환하는 백엔드-DB 간의 필수 연동 사이클을 구축했습니다.

---

### sqlServer_advanced
**코드 설명**
DB 연결 유실(PROTOCOL_CONNECTION_LOST)을 막기 위해 커넥션 풀을 도입하고, DB 설정 파일(`database.js`)과 API 라우팅 서버(`server.js`)를 분리한 뒤, 기초적인 API 인증 키 보안을 적용한 실무형 서버 실습입니다.

**사용된 문법**
* **커넥션 풀 및 모듈화:** `mysql.createPool()`, `module.exports`
* **보안 및 상태 코드 제어:** 401(Unauthorized), 404(Not Found), 500(Internal Server Error) 분기 처리 및 에러 메시지 캡슐화

**결과물 및 이해**
* 단일 파일에 뭉쳐있던 코드를 역할별로 분리(관심사 분리)하여 유지보수성을 높였습니다. 
* URL 파라미터를 활용한 신분증(API Key) 검증 로직과 포괄적 에러 메시지 처리를 통해 실제 서비스 배포 시 필요한 안전한 서버 구조를 완성했습니다. 
* (추가 성과) DataGrip 툴을 연동하며 트랜잭션의 수동 커밋(Manual Commit)과 자동 커밋(Auto-Commit)의 차이를 명확히 이해하고 데이터 영구 저장 문제를 해결했습니다.

---

### postServer
**코드 설명**
동일한 API 경로(`/api/users`)에서 HTTP 메서드(`GET`, `POST`)에 따라 데이터 조회와 생성을 분기 처리하고, 클라이언트가 전송한 JSON 본문(Body)을 파싱해 검증한 뒤 TiDB 클라우드 데이터베이스에 안전하게 삽입하는 실습입니다.

**사용된 문법**
* **HTTP 메서드 분기:** `req.method` (`GET`, `POST` 구분)
* **스트림 데이터 수신 및 파싱:** `req.on('data')`, `req.on('end')`, `JSON.parse()`
* **보안 쿼리 및 응답 처리:** 파라미터화된 쿼리(`?` 바인딩), `result.insertId`, 상태 코드 `201 Created`, `400 Bad Request`

**결과물 및 이해**
* 네트워크를 통해 조각(Chunk) 단위로 들어오는 요청 바디 데이터를 문자열로 조립하고 예외 처리(`try-catch`)를 거쳐 객체화하는 순수 Node.js의 데이터 처리 흐름을 파악했습니다.
* 사용자 입력값을 쿼리 문자열에 직접 결합하지 않고 `?` 바인딩으로 전달하여 SQL 인젝션 공격을 원천 차단하는 실무형 데이터 삽입 방식을 구현했습니다.


---

### crudServer
**코드 설명**
기존 조회(`GET`)와 생성(`POST`)에 더해 특정 유저 단건 조회(`GET /api/users/:id`), 정보 수정(`PUT`), 삭제(`DELETE`) 기능을 모두 구현하고, 반복되는 요청 본문(Body) 파싱 로직을 비동기 헬퍼 함수로 분리하여 완성한 전체 CRUD REST API 서버 실습입니다.

**사용된 문법**
* **비동기 처리 및 모듈화:** `Promise`, `async/await`, `parseRequestBody(req)` 헬퍼 함수
* **동적 경로 파라미터 추출:** 정규식 매칭 `pathname.match(/^\/api\/users\/(\d+)$/)`
* **DB 변경 검증:** `UPDATE`, `DELETE` 쿼리 실행 결과의 `result.affectedRows` 확인

**결과물 및 이해**
* 프레임워크(Express 등) 없이 순수 Node.js만으로 URL 경로 끝의 숫자 ID를 파싱하는 동적 라우팅 원리를 구현했습니다.
* `req.on('data')`와 `req.on('end')`로 반복되던 스트림 수신 코드를 `Promise` 기반 함수로 추상화해 코드 중복을 줄이고 가독성을 높였습니다.
* 수정·삭제 시 대상 ID가 존재하지 않더라도 SQL 에러가 발생하지 않는 특성을 이해하고, `affectedRows === 0` 조건을 검사해 정확한 `404 Not Found` 응답을 반환하도록 처리했습니다.


---

### searchServer
**코드 설명**
쿼리 파라미터를 조합해 동적으로 SQL `WHERE` 절을 생성하여 직군 필터링, 키워드 부분 검색, 정렬(`ASC`/`DESC`), 페이지네이션(`LIMIT`/`OFFSET`)을 지원하는 API 서버와, 이를 브라우저에서 직접 조작·확인할 수 있는 단일 HTML/JS 프론트엔드 화면(`index.html`)을 통합한 풀스택 실습입니다.

**사용된 문법**
* **백엔드 (`server.js`):**
  * **정적 파일 서빙 & CORS:** `fs.readFile()`, `path.join(__dirname, 'index.html')`, `Access-Control-Allow-Origin`
  * **동적 SQL 조립:** `conditions` 배열, `join(' AND ')`, `LIKE ?` 바인딩
  * **정렬 화이트리스트 & 페이지네이션:** 삼항 연산자(`DESC`/`ASC` 제한), `parseInt()`, `Math.max()`, `Math.min()`, `LIMIT ? OFFSET ?`
  * **공용 DB 모듈 연동:** `require('../database')`, `path.join(__dirname, '.env')` 기반 환경 변수 로드
* **프론트엔드 (`index.html`):**
  * **비동기 API 통신:** `fetch()`, `async/await`, `URLSearchParams`, `res.json()`
  * **DOM 제어 & 렌더링:** `document.getElementById()`, `Array.map().join('')`, `innerHTML`
  * **이벤트 처리:** `addEventListener('click' | 'keydown' | 'change')`, `disabled` 버튼 상태 제어

**결과물 및 이해**
* 사용자가 전달한 조건 유무에 따라 유동적으로 `WHERE` 절을 조합하고, 부분 일치 검색(`%검색어%`)과 `ORDER BY` 화이트리스트 검증을 통해 SQL 인젝션을 방어하는 안전한 조회 API를 구현했습니다.
* `http://localhost:8080` 접속 시 `index.html`을 직접 내려주고 CORS 헤더를 허용해, 별도의 프론트엔드 서버 없이도 검색·직군 필터·정렬·페이지네이션을 브라우저에서 즉시 테스트할 수 있는 통합 구조를 완성했습니다.
* `node/` 바로 아래에 `database.js`와 `.env`를 공용으로 두고 `.gitignore`로 `.env`를 격리해, 여러 실습 서버에서 중복 없이 TiDB 클라우드(`study_db`)에 안전하게 연결하는 프로젝트 구조로 개선했습니다.


---

### promiseServer
**코드 설명**
기존 `searchServer`의 콜백(Callback) 기반 DB 조회 방식을 `mysql2`의 `.promise()`와 `async/await` 패턴으로 전환하고, 동적 조건에 맞는 목록 조회와 전체 개수(`COUNT(*)`) 조회 쿼리를 연속으로 실행해 `total`·`totalPages` 정보까지 함께 반환하는 API 실습입니다.

**사용된 문법**
* **Promise 기반 DB 연동:** `require('../database').promise()`, `async (req, res) => {}`, `await db.query(...)`
* **구조 분해 할당 및 전개 연산자:** `const [results] = ...`, `const [[{ total }]] = ...`, `[...params, limit, offset]`
* **전체 페이지 계산:** `SELECT COUNT(*) AS total`, `Math.ceil(total / limit)`
* **통합 에러 처리:** `try / catch` 블록을 통한 DB 오류 일괄 처리

**결과물 및 이해**
* 별도의 DB 설정 파일 없이 기존 공용 `database.js` 커넥션 풀에 `.promise()`만 붙여 `async/await` 인터페이스로 전환했습니다.
* 콜백을 중첩하지 않고도 목록 조회 쿼리와 전체 개수 조회 쿼리를 위에서 아래로 깔끔하게 연속 실행해, 실무 페이지네이션에 필요한 `total`과 `totalPages`를 응답에 포함했습니다.
* 쿼리마다 반복되던 `if (err)` 분기를 하나의 `try / catch` 블록으로 통합해 가독성을 높였으며, 향후 계층형 아키텍처(Controller-Service-Repository)로 확장할 수 있는 비동기 기반을 마련했습니다.


---

### expressServer
**코드 설명**
순수 Node.js(`http`) 모듈로 구현했던 기존 CRUD·검색·필터링·페이지네이션 API를 **Express** 프레임워크와 **미들웨어(Middleware)** 구조로 통합·리팩토링한 실습입니다. URL 분기, JSON Body 파싱, CORS 허용, API 키 인증 검문소, 공통 에러 처리를 미들웨어 체인으로 분리해 계층형 아키텍처로 확장하기 좋은 기반을 구성했습니다.

**사용된 문법**
* **Express 기본 & 미들웨어:** `express()`, `app.use(cors())`, `app.use(express.json())`, `app.listen()`
* **라우팅 & 파라미터 자동 추출:** `app.get()`, `app.post()`, `app.put()`, `app.delete()`, `/api/users/:id`, `req.params`, `req.query`, `req.body`
* **미들웨어 체인 & 인증 분리:** `authMiddleware(req, res, next)`, `app.use('/api', authMiddleware)`, `next()`
* **공통 예외·에러 처리:** 404 폴백 미들웨어 `app.use((req, res) => ...)`, 에러 처리 미들웨어 `app.use((err, req, res, next) => ...)`, `next(err)`
* **응답 헬퍼:** `res.status(code).json(...)`
* **공용 환경 변수 경로 고정 (`database.js`):** `path.join(__dirname, '.env')`

**결과물 및 이해**
* **URL 분기 및 ID 추출 단순화:** 기존 `http` 모듈에서 `new URL()`로 주소를 쪼개고 `if (req.method === ...)`와 정규식(`match`)으로 ID를 추출하던 방식을, Express의 `app.get('/api/users/:id')`, `app.post()`, `app.put()`, `app.delete()`와 `req.params.id` 자동 추출로 대체해 코드 길이를 크게 줄였습니다.
* **요청 데이터 파싱 및 응답 처리 자동화:** `req.on('data')`와 `JSON.parse()`로 직접 만들던 Body 파싱 헬퍼 함수를 `app.use(express.json())` 한 줄로 대체해 `req.body`를 바로 사용하고, `res.setHeader()`와 `res.end(JSON.stringify(...))`의 반복도 `app.use(cors())` 및 `res.status(code).json(...)`으로 간소화했습니다.
* **공통 관심사 분리 (미들웨어 체인):** 라우터마다 중복되던 API 키 검사를 `authMiddleware`로 분리해 `/api` 경로 전체에 일괄 적용하고, 각 라우터의 예외는 `next(err)`로 넘겨 맨 아래 공통 에러 처리 미들웨어(인자 4개)에서 한 번에 응답하는 흐름을 익혔습니다.
* **단일 서버 통합 및 환경 변수 안정화:** 기존에 분리되어 있던 `crudServer`(등록·수정·삭제)와 `searchServer`/`promiseServer`(동적 검색·필터링·페이지네이션)의 기능을 하나의 Express 서버로 통합했으며, 공용 `node/database.js`에서 `.env` 경로를 `path.join(__dirname, '.env')`로 고정해 어느 하위 폴더에서 실행해도 안정적으로 TiDB에 연결되도록 개선했습니다.