const http = require('http');
// 기존 공용 database.js의 pool에 .promise()만 붙여 Promise 모드로 사용
const db = require('../database').promise();

const server = http.createServer(async (req, res) => {
    // 브라우저 요청 허용 (CORS)
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Content-Type', 'application/json; charset=utf-8');

    const reqUrl = new URL(req.url, `http://${req.headers.host}`);
    const pathname = reqUrl.pathname;
    const secretKey = reqUrl.searchParams.get('key');

    // 1. 공통 API 키 인증
    if (secretKey !== 'super_secret_123') {
        res.statusCode = 401;
        return res.end(JSON.stringify({ message: "접근 권한이 없습니다." }));
    }

    // 2. [GET] async/await 기반 동적 검색, 필터링, 페이지네이션 (/api/users)
    if (req.method === 'GET' && pathname === '/api/users') {
        const role = reqUrl.searchParams.get('role');
        const keyword = reqUrl.searchParams.get('search');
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
        const listQuery = `SELECT * FROM users ${whereClause} ORDER BY id ${sort} LIMIT ? OFFSET ?`;
        const countQuery = `SELECT COUNT(*) AS total FROM users ${whereClause}`;

        try {
            // 콜백 중첩 없이 DB 쿼리 2개를 위에서 아래로 깔끔하게 연속 실행
            const [results] = await db.query(listQuery, [...params, limit, offset]);
            const [[{ total }]] = await db.query(countQuery, params);

            res.end(JSON.stringify({
                page,
                limit,
                total,                         // 조건에 맞는 전체 인원 수
                totalPages: Math.ceil(total / limit), // 전체 페이지 수
                count: results.length,         // 현재 페이지 인원 수
                data: results
            }));
        } catch (err) {
            console.error('DB 조회 에러:', err.message);
            res.statusCode = 500;
            res.end(JSON.stringify({ error: "데이터 조회 중 오류가 발생했습니다." }));
        }
    } else {
        res.statusCode = 404;
        res.end(JSON.stringify({ message: "지원하지 않는 경로이거나 HTTP 메서드입니다." }));
    }
});

const PORT = 8080;
server.listen(PORT, () => {
    console.log(`🚀 Promise(async/await) API 서버 실행 중: http://localhost:${PORT}`);
});