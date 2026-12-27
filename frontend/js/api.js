// Общий клиент REST API
const API = "";  // сервер и фронтенд served с одного адреса

async function apiGet(path) {
    const res = await fetch(API + path);
    if (!res.ok) throw new Error("Ошибка запроса: " + res.status);
    return res.json();
}

async function apiSend(path, method, body, token) {
    const res = await fetch(API + path, {
        method,
        headers: {
            "Content-Type": "application/json",
            ...(token ? { "X-Token": token } : {}),
        },
        body: JSON.stringify(body),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || "Ошибка: " + res.status);
    return data;
}

function escapeHtml(value) {
    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;");
}

function formatDate(value) {
    // 2026-06-14 -> 14.06.2026; 2026-06-14 10:00:00 -> 14.06.2026
    const m = String(value).match(/^(\d{4})-(\d{2})-(\d{2})/);
    return m ? `${m[3]}.${m[2]}.${m[1]}` : value;
}
