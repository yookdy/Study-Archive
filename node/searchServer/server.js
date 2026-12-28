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

    // 2. [GET] 동적 검색, 필터링, 페이지네이션 (/api/users)
    if (req.method === 'GET' && pathname === '/api/users') {
        // 쿼리스트링에서 조건 추출 (없으면 null 또는 기본값)
        const role = reqUrl.searchParams.get('role');       // 예: ?role=백엔드
        const keyword = reqUrl.searchParams.get('search');  // 예: ?search=유
        const sort = reqUrl.searchParams.get('sort') === 'desc' ? 'DESC' : 'ASC'; // 정렬 방향 (화이트리스트 검증)

        // 페이지네이션 파라미터 (기본값: 1페이지, 5개씩)
        const page = Math.max(1, parseInt(reqUrl.searchParams.get('page'), 10) || 1);
        const limit = Math.min(50, Math.max(1, parseInt(reqUrl.searchParams.get('limit'), 10) || 5));
        const offset = (page - 1) * limit;

        // 동적 SQL 조립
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

        // LIMIT과 OFFSET 값도 바인딩 파라미터로 전달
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
    console.log(`🚀 검색·필터링 API 서버 실행 중: 포트 ${PORT}`);
});