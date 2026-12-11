import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './app.jsx';
import './App.css';

// index.html의 <div id="root">를 찾아 최상위 App 컴포넌트를 마운트
ReactDOM.createRoot(document.getElementById('root')).render(
    <React.StrictMode>
        <App />
    </React.StrictMode>
);