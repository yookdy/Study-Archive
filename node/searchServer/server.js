const http = require('http');
const fs = require('fs');
const path = require('path');
const path = require('path');
require('dotenv').config({ path: path.join(__dirname, '.env') });

const server = http.createServer((req, res) => {
    // 브라우저 요청을 위한 CORS 헤더 허용
    res.setHeader('Access-Control-Allow-Origin', '*');

    const reqUrl = new URL(req.url, `http://${req.headers.host}`);
    const pathname = reqUrl.pathname;

    // 1. [GET] 메인 HTML 화면 제공 (/)
    if (req.method === 'GET' && pathname === '/') {
        const filePath = path.join(__dirname, 'index.html');
        return fs.readFile(filePath, (err, content) => {
            if (err) {
                res.statusCode = 500;
                res.setHeader('Content-Type', 'text/plain; charset=utf-8');
                return res.end('HTML 파일을 읽지 못했습니다.');
            }
            res.setHeader('Content-Type', 'text/html; charset=utf-8');
            res.end(content);
        });
    }

    // 아래 API 응답은 모두 JSON 형식
    res.setHeader('Content-Type', 'application/json; charset=utf-8');

    const secretKey = reqUrl.searchParams.get('key');

    // 2. 공통 API 키 인증
    if (secretKey !== 'super_secret_123') {
        res.statusCode = 401;
        return res.end(JSON.stringify({ message: "접근 권한이 없습니다." }));
    }

    // 3. [GET] 동적 검색, 필터링, 정렬, 페이지네이션 (/api/users)
    if (req.method === 'GET' && pathname === '/api/users') {
        const role = reqUrl.searchParams.get('role');
        const keyword = reqUrl.searchParams.get('search'); //쿼리로 &search=유 로 서버에 전달받음
        const sort = reqUrl.searchParams.get('sort') === 'desc' ? 'DESC' : 'ASC';

        const page = Math.max(1, parseInt(reqUrl.searchParams.get('page'), 10) || 1);
        const limit = Math.min(50, Math.max(1, parseInt(reqUrl.searchParams.get('limit'), 10) || 5));
        const offset = (page - 1) * limit;

        const conditions = [];
        const params = [];

        if (role) {
            conditions.push('role LIKE ?');
            params.push(`%${role}%`);
        }

        if (keyword) {
            conditions.push('name LIKE ?');
            params.push(`%${keyword}%`);
        }

        const whereClause = conditions.length > 0 ? `WHERE ${conditions.join(' AND ')}` : '';
        const query = `SELECT * FROM users ${whereClause} ORDER BY id ${sort} LIMIT ? OFFSET ?`;

        params.push(limit, offset);

        db.query(query, params, (err, results) => {
            if (err) {
                res.statusCode = 500;
                return res.end(JSON.stringify({ error: "데이터 조회 중 오류가 발생했습니다." }));
            }

            res.end(JSON.stringify({
                page,
                limit,
                count: results.length,
                data: results
            }));
        });
    } else {
        res.statusCode = 404;
        res.end(JSON.stringify({ message: "지원하지 않는 경로이거나 HTTP 메서드입니다." }));
    }
});

const PORT = 8080;
server.listen(PORT, () => {
    console.log(`🚀 검색·필터링 API 서버 실행 중: http://localhost:${PORT}`);
});