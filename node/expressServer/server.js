const express = require('express');
const cors = require('cors');
const db = require('../database').promise();

const app = express();

// === 1. 공통 미들웨어 ===
app.use(cors());          // CORS 허용 헤더 자동 추가
app.use(express.json());  // POST/PUT 요청의 JSON Body를 자동으로 req.body에 파싱

// === 2. 인증 미들웨어 (검문소) ===
const authMiddleware = (req, res, next) => {
    const secretKey = req.query.key;
    if (secretKey !== 'super_secret_123') {
        return res.status(401).json({ message: '접근 권한이 없습니다.' });
    }
    next(); // 통과 시 다음 미들웨어(라우터)로 이동
};

// /api 로 시작하는 모든 요청에 인증 미들웨어 적용
app.use('/api', authMiddleware);

// === 3. API 라우터 ===

// [GET] 동적 검색, 필터링, 정렬, 페이지네이션
app.get('/api/users', async (req, res, next) => {
    try {
        const { role, search: keyword } = req.query;
        const sort = req.query.sort === 'desc' ? 'DESC' : 'ASC';

        const page = Math.max(1, parseInt(req.query.page, 10) || 1);
        const limit = Math.min(50, Math.max(1, parseInt(req.query.limit, 10) || 5));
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

        const [results] = await db.query(listQuery, [...params, limit, offset]);
        const [[{ total }]] = await db.query(countQuery, params);

        res.json({
            page,
            limit,
            total,
            totalPages: Math.ceil(total / limit),
            count: results.length,
            data: results
        });
    } catch (err) {
        next(err); // 에러가 나면 아래 공통 에러 처리 미들웨어로 전달
    }
});

// [GET] 특정 유저 단건 조회 (:id 파라미터 자동 추출)
app.get('/api/users/:id', async (req, res, next) => {
    try {
        const { id } = req.params;
        const [rows] = await db.query('SELECT * FROM users WHERE id = ?', [id]);

        if (rows.length === 0) {
            return res.status(404).json({ message: '해당 유저를 찾을 수 없습니다.' });
        }
        res.json(rows[0]);
    } catch (err) {
        next(err);
    }
});

// [POST] 유저 등록 (req.body 바로 사용)
app.post('/api/users', async (req, res, next) => {
    try {
        const { name, role } = req.body;
        if (!name || !role) {
            return res.status(400).json({ message: 'name과 role은 필수입니다.' });
        }

        const [result] = await db.query(
            'INSERT INTO users (name, role) VALUES (?, ?)',
            [name, role]
        );
        res.status(201).json({
            message: '등록 완료',
            id: result.insertId,
            name,
            role
        });
    } catch (err) {
        next(err);
    }
});

// [PUT] 유저 수정
app.put('/api/users/:id', async (req, res, next) => {
    try {
        const { id } = req.params;
        const { name, role } = req.body;
        if (!name || !role) {
            return res.status(400).json({ message: 'name과 role은 필수입니다.' });
        }

        const [result] = await db.query(
            'UPDATE users SET name = ?, role = ? WHERE id = ?',
            [name, role, id]
        );
        if (result.affectedRows === 0) {
            return res.status(404).json({ message: '수정할 유저가 없습니다.' });
        }
        res.json({ message: '수정 완료', id: Number(id), name, role });
    } catch (err) {
        next(err);
    }
});

// [DELETE] 유저 삭제
app.delete('/api/users/:id', async (req, res, next) => {
    try {
        const { id } = req.params;
        const [result] = await db.query('DELETE FROM users WHERE id = ?', [id]);

        if (result.affectedRows === 0) {
            return res.status(404).json({ message: '삭제할 유저가 없습니다.' });
        }
        res.json({ message: '삭제 완료', id: Number(id) });
    } catch (err) {
        next(err);
    }
});

// === 4. 없는 경로(404) 처리 ===
app.use((req, res) => {
    res.status(404).json({ message: '지원하지 않는 경로이거나 HTTP 메서드입니다.' });
});

// === 5. 공통 에러 처리 미들웨어 (인자 4개 필수) ===
app.use((err, req, res, next) => {
    console.error('서버 에러:', err.message);
    res.status(500).json({ error: '서버 내부 오류가 발생했습니다.' });
});

const PORT = 8080;
app.listen(PORT, () => {
    console.log(`🚀 Express API 서버 실행 중: http://localhost:${PORT}`);
});