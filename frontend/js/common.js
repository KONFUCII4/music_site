// Навигация и инициализация общих элементов страницы
const PAGES = [
    ["index.html", "Главная"],
    ["news.html", "Новости"],
    ["events.html", "Концерты"],
    ["media.html", "Медиа"],
    ["admin.html", "Админ-панель"],
];

function renderNav() {
    const nav = document.querySelector("nav.site-nav");
    if (!nav) return;
    const current = location.pathname.split("/").pop() || "index.html";
    nav.innerHTML = PAGES.map(([href, label]) =>
        `<a href="${href}"${current === href ? ' class="active"' : ""}>${label}</a>`
    ).join("");
}

document.addEventListener("DOMContentLoaded", renderNav);
