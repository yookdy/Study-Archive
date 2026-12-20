const http = require('http');
const db = require('./database');

// JSON 본문(Body)을 비동기적으로 읽어와 객체로 변환하는 헬퍼 함수
function parseRequestBody(req) {
    return new Promise((resolve, reject) => {
        let body = '';
        req.on('data', chunk => {
            body += chunk.toString();
        });
        req.on('end', () => {
            try {
                resolve(body ? JSON.parse(body) : {});
            } catch (err) {
                reject(err);
            }
        });
        req.on('error', err => reject(err));
    });
}

const server = http.createServer(async (req, res) => {
    res.setHeader('Content-Type', 'application/json; charset=utf-8');

    const reqUrl = new URL(req.url, `http://${req.headers.host}`);
    const pathname = reqUrl.pathname;
    const secretKey = reqUrl.searchParams.get('key');

    // 1. 공통 API 키 인증
    if (secretKey !== 'super_secret_123') {
        res.statusCode = 401;
        return res.end(JSON.stringify({ message: "접근 권한이 없습니다." }));
    }

    // 정규식으로 '/api/users/숫자' 형태의 경로에서 id 추출 (예: /api/users/60001)
    const userIdMatch = pathname.match(/^\/api\/users\/(\d+)$/);
    const userId = userIdMatch ? Number(userIdMatch[1]) : null;

    // 2. [GET] 전체 유저 조회 (/api/users)
    if (req.method === 'GET' && pathname === '/api/users') {
        db.query('SELECT * FROM users', (err, results) => {
            if (err) {
                res.statusCode = 500;
                return res.end(JSON.stringify({ error: "서버 내부 오류가 발생했습니다." }));
            }
            res.end(JSON.stringify(results));
        });
    }
    // 3. [GET] 특정 유저 단건 조회 (/api/users/:id)
    else if (req.method === 'GET' && userId !== null) {
        db.query('SELECT * FROM users WHERE id = ?', [userId], (err, results) => {
            if (err) {
                res.statusCode = 500;
                return res.end(JSON.stringify({ error: "서버 내부 오류가 발생했습니다." }));
            }
            if (results.length === 0) {
                res.statusCode = 404;
                return res.end(JSON.stringify({ message: "해당 ID의 유저를 찾을 수 없습니다." }));
            }
            res.end(JSON.stringify(results[0]));
        });
    }
    // 4. [POST] 새 유저 등록 (/api/users)
    else if (req.method === 'POST' && pathname === '/api/users') {
        try {
            const { name, role } = await parseRequestBody(req);
            if (!name || !role) {
                res.statusCode = 400;
                return res.end(JSON.stringify({ message: "이름(name)과 직군(role)을 모두 입력해야 합니다." }));
            }

            db.query('INSERT INTO users (name, role) VALUES (?, ?)', [name, role], (err, result) => {
                if (err) {
                    res.statusCode = 500;
                    return res.end(JSON.stringify({ error: "데이터 저장 중 오류가 발생했습니다." }));
                }
                res.statusCode = 201;
                res.end(JSON.stringify({ message: "유저 등록 성공", insertedId: result.insertId }));
            });
        } catch {
            res.statusCode = 400;
            res.end(JSON.stringify({ message: "잘못된 JSON 데이터 형식입니다." }));
        }
    }
    // 5. [PUT] 특정 유저 정보 수정 (/api/users/:id)
    else if (req.method === 'PUT' && userId !== null) {
        try {
            const { name, role } = await parseRequestBody(req);
            if (!name || !role) {
                res.statusCode = 400;
                return res.end(JSON.stringify({ message: "수정할 이름(name)과 직군(role)을 모두 입력해야 합니다." }));
            }

            const query = 'UPDATE users SET name = ?, role = ? WHERE id = ?';
            db.query(query, [name, role, userId], (err, result) => {
                if (err) {
                    res.statusCode = 500;
                    return res.end(JSON.stringify({ error: "데이터 수정 중 오류가 발생했습니다." }));
                }
                if (result.affectedRows === 0) {
                    res.statusCode = 404;
                    return res.end(JSON.stringify({ message: "수정할 유저를 찾을 수 없습니다." }));
                }
                res.end(JSON.stringify({ message: "유저 정보가 성공적으로 수정되었습니다.", id: userId }));
            });
        } catch {
            res.statusCode = 400;
            res.end(JSON.stringify({ message: "잘못된 JSON 데이터 형식입니다." }));
        }
    }
    // 6. [DELETE] 특정 유저 삭제 (/api/users/:id)
    else if (req.method === 'DELETE' && userId !== null) {
        db.query('DELETE FROM users WHERE id = ?', [userId], (err, result) => {
            if (err) {
                res.statusCode = 500;
                return res.end(JSON.stringify({ error: "데이터 삭제 중 오류가 발생했습니다." }));
            }
            if (result.affectedRows === 0) {
                res.statusCode = 404;
                return res.end(JSON.stringify({ message: "삭제할 유저를 찾을 수 없습니다." }));
            }
            res.end(JSON.stringify({ message: "유저가 성공적으로 삭제되었습니다.", id: userId }));
        });
    }
    else {
        res.statusCode = 404;
        res.end(JSON.stringify({ message: "지원하지 않는 경로이거나 HTTP 메서드입니다." }));
    }
});

const PORT = 8080;
server.listen(PORT, () => {
    console.log(`🚀 전체 CRUD API 서버 실행 중: 포트 ${PORT}`);
});