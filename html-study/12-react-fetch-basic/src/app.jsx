import React, { useState } from 'react'; // <-- 첫 줄을 이렇게 수정!

const API_URL = 'https://jsonplaceholder.typicode.com/posts?_limit=5';

export default function App() {
    const [posts, setPosts] = useState([]);
    const [status, setStatus] = useState('대기 중');
    const [isError, setIsError] = useState(false);
    const [isLoading, setIsLoading] = useState(false);

    async function fetchPosts() {
        setIsLoading(true);
        setStatus('데이터 불러오는 중...');
        setIsError(false);
        setPosts([]);

        try {
            const response = await fetch(API_URL);
            if (!response.ok) {
                throw new Error(`HTTP 오류! 상태 코드: ${response.status}`);
            }

            const data = await response.json();
            setPosts(data);
            setStatus(`완료 (${data.length}건 로드됨)`);
        } catch (error) {
            setStatus(`오류 발생: ${error.message}`);
            setIsError(true);
        } finally {
            setIsLoading(false);
        }
    }

    return (
        <div>
            <h1>React 외부 API 게시글 불러오기</h1>
            <p>버튼을 클릭하면 상태(State)가 업데이트되며 화면이 자동으로 렌더링됩니다.</p>

            <div className="controls">
                <button onClick={fetchPosts} disabled={isLoading}>
                    데이터 불러오기
                </button>
                <span className={`status ${isError ? 'error' : ''}`}>
                    {status}
                </span>
            </div>

            <div>
                {posts.map((post) => (
                    <div key={post.id} className="post-card">
                        <h3>{post.id}. {post.title}</h3>
                        <p>{post.body}</p>
                    </div>
                ))}
            </div>
        </div>
    );
}