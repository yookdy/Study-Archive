const loadBtn = document.getElementById('load-btn'); // 버튼 요소를 가져와 변수에 할당
const statusText = document.getElementById('status-text'); // 상태 표시 텍스트 요소를 가져와 변수에 할당
const postContainer = document.getElementById('post-container'); // 게시글을 담을 컨테이너 요소를 가져와 변수에 할당

// 외부 무료 테스트 API (게시글 5개만 제한하여 요청)
const API_URL = 'https://jsonplaceholder.typicode.com/posts?_limit=5';

async function fetchPosts() {
    // 1. 요청 시작 전 UI 상태 초기화 (중복 클릭 방지 및 로딩 표시)
    loadBtn.disabled = true;
    statusText.textContent = '데이터 불러오는 중...';
    statusText.classList.remove('error');
    postContainer.innerHTML = '';

    try {
        // 2. 서버에 HTTP GET 요청 전송 후 응답 대기
        const response = await fetch(API_URL); //async로 위에 할당 내용하고 연결

        // HTTP 상태 코드가 200~299 범위가 아닐 경우 에러 처리
        if (!response.ok) {
            throw new Error(`HTTP 오류! 상태 코드: ${response.status}`);
        }

        // 3. 응답 본문을 JSON 객체 배열로 파싱
        const posts = await response.json();  //response를 posts에 할당

        // 4. 받아온 데이터를 순회하며 HTML 요소 생성 및 삽입
        posts.forEach(post => { //posts의 각 post를 순회하며 card 생성
            const card = document.createElement('div');
            card.className = 'post-card';

            const title = document.createElement('h3');
            title.textContent = `${post.id}. ${post.title}`;

            const body = document.createElement('p');
            body.textContent = post.body;

            card.appendChild(title);
            card.appendChild(body);
            postContainer.appendChild(card);
        });

        statusText.textContent = `완료 (${posts.length}건 로드됨)`;
    } catch (error) {
        // 5. 네트워크 단절이나 HTTP 오류 발생 시 사용자에게 안내
        statusText.textContent = `오류 발생: ${error.message}`;
        statusText.classList.add('error');
    } finally {
        // 6. 성공/실패 여부와 무관하게 버튼 활성화 복구
        loadBtn.disabled = false;
    }
}

loadBtn.addEventListener('click', fetchPosts);