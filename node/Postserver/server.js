const http = require('http');
const db = require('./database');

const server = http.createServer((req, res) => {
    res.setHeader('Content-Type', 'application/json; charset=utf-8');

    const reqUrl = new URL(req.url, `http://${req.headers.host}`);
    const pathname = reqUrl.pathname;
    const secretKey = reqUrl.searchParams.get('key');

    // 1. 공통 API 키 인증
    if (secretKey !== 'super_secret_123') {
        res.statusCode = 401;
        return res.end(JSON.stringify({ message: "접근 권한이 없습니다." }));
    }

    // 2. [GET] 전체 유저 목록 조회
    if (req.method === 'GET' && pathname === '/api/users') {
        db.query('SELECT * FROM users', (err, results) => {
            if (err) {
                res.statusCode = 500;
                return res.end(JSON.stringify({ error: "서버 내부 오류가 발생했습니다." }));
            }
            res.end(JSON.stringify(results));
        });
    } 
    // 3. [POST] 새로운 유저 데이터 추가
    else if (req.method === 'POST' && pathname === '/api/users') {
        let body = '';

        // 네트워크를 통해 조각(Chunk) 단위로 들어오는 데이터를 하나로 합침
        req.on('data', chunk => {
            body += chunk.toString();
        });

        // 데이터 수신이 모두 완료되면 실행
        req.on('end', () => {
            try {
                const { name, role } = JSON.parse(body);

                // 입력값 유효성 검사 (빈 값 차단)
                if (!name || !role) {
                    res.statusCode = 400; // Bad Request
                    return res.end(JSON.stringify({ message: "이름(name)과 직군(role)을 모두 입력해야 합니다." }));
                }

                // SQL 인젝션 방어를 위한 파라미터화된 쿼리(? 사용)
                const query = 'INSERT INTO users (name, role) VALUES (?, ?)';
                db.query(query, [name, role], (err, result) => {
                    if (err) {
                        res.statusCode = 500;
                        return res.end(JSON.stringify({ error: "데이터 저장 중 오류가 발생했습니다." }));
                    }
                    
                    res.statusCode = 201; // Created (생성 성공 표준 코드)
                    res.end(JSON.stringify({ 
                        message: "유저가 성공적으로 등록되었습니다.", 
                        insertedId: result.insertId 
                    }));
                });

            } catch (parseError) {
                // 클라이언트가 올바른 JSON 형식으로 보내지 않았을 때 방어
                res.statusCode = 400;
                res.end(JSON.stringify({ message: "잘못된 JSON 데이터 형식입니다." }));
            }
        });
    } 
    else {
        res.statusCode = 404;
        res.end(JSON.stringify({ message: "지원하지 않는 경로이거나 HTTP 메서드입니다." }));
    }
});

const PORT = 8080;
server.listen(PORT, () => {
    console.log(`🚀 POST 지원 API 서버 실행 중: 포트 ${PORT}`);
});