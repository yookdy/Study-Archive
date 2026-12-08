// 1. 재사용할 HTML 구조와 스타일을 <template>으로 정의
const template = document.createElement('template');
template.innerHTML = `
    <style>
        /* Shadow DOM 내부에 작성되어 외부 CSS와 충돌하지 않고 독립적으로 적용됨 */
        .card {
            border: 1px solid #ddd;
            border-radius: 8px;
            padding: 16px;
            margin-bottom: 12px;
            background-color: #f9f9f9;
            font-family: sans-serif;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        }
        h3 { margin: 0 0 8px 0; color: #007bff; }
        p { margin: 4px 0; color: #333; font-size: 0.95em; }
        .badge {
            display: inline-block;
            background-color: #e9ecef;
            padding: 3px 8px;
            border-radius: 12px;
            font-size: 0.8em;
            margin-top: 8px;
            font-weight: bold;
        }
    </style>
    <div class="card">
        <h3 id="name"></h3>
        <p id="role"></p>
        <span class="badge" id="stack"></span>
    </div>
`;

class ProfileCard extends HTMLElement{
    constructor(){
        super();
        this.attachShadow({mode: 'open'});
        this.shadowRoot.appendChild(template.content.cloneNode(true));
    }
    connectedCallback(){
        this.shadowRoot.getElementById('name').textContent = this.getAttribute('name') || '이름 없음';
        this.shadowRoot.getElementById('role').textContent = this.getAttribute('role') || '역할 없음';
        this.shadowRoot.getElementById('stack').textContent = this.getAttribute('stack') || '스택 없음';
    }
}

customElements.define('profile-card', ProfileCard);