// Логика административной панели: вход, CRUD через REST API
let token = localStorage.getItem("admin_token") || "";

function showMsg(id, text, ok) {
    const el = document.getElementById(id);
    el.textContent = text;
    el.className = ok ? "ok" : "error";
}

async function loadAll() {
    // Информация о группе
    const band = await apiGet("/api/band");
    document.getElementById("band-name").value = band.name;
    document.getElementById("band-desc").value = band.description;
    document.getElementById("band-genre").value = band.genre;
    document.getElementById("band-founded").value = band.founded;

    // Участники
    const members = await apiGet("/api/band/members");
    document.getElementById("members-admin").innerHTML = members.map(m =>
        `<div class="card" style="margin:8px 0">
            <b>${escapeHtml(m.name)}</b> — ${escapeHtml(m.role)}
            <button class="secondary" data-del-member="${m.id}">Удалить</button>
         </div>`
    ).join("") || "<p class='muted'>Пока нет участников.</p>";

    // Новости
    const news = await apiGet("/api/news");
    document.getElementById("news-admin").innerHTML = news.map(n =>
        `<div class="card" style="margin:8px 0">
            <b>${escapeHtml(n.title)}</b> <span class="muted">(${formatDate(n.published_at)})</span>
            <button class="secondary" data-del-news="${n.id}">Удалить</button>
         </div>`
    ).join("") || "<p class='muted'>Пока нет новостей.</p>";

    // Мероприятия
    const events = await apiGet("/api/events");
    document.getElementById("events-admin").innerHTML = events.map(ev =>
        `<div class="card" style="margin:8px 0">
            <b>${escapeHtml(ev.title)}</b> — ${formatDate(ev.event_date)}, ${escapeHtml(ev.venue)}
            ${ev.tickets.map(t => `<span class="muted"> · ${escapeHtml(t.type)}: ${t.price} ₽ × ${t.quantity}</span>`).join("")}
            <button class="secondary" data-del-event="${ev.id}">Удалить</button>
         </div>`
    ).join("") || "<p class='muted'>Пока нет мероприятий.</p>";

    await loadOrders();
}

async function loadOrders() {
    const res = await fetch("/api/events/admin/orders", { headers: { "X-Token": token } });
    if (!res.ok) throw new Error("Ошибка загрузки заказов: " + res.status);
    const orders = await res.json();
    document.getElementById("orders-admin").innerHTML = orders.length ? orders.map(o =>
        `<div class="card" style="margin:8px 0">
            Заказ №${o.id}: ${escapeHtml(o.customer_name)} — ${escapeHtml(o.event_title)},
            ${escapeHtml(o.ticket_type)} × ${o.quantity}
            (<span class="muted">${escapeHtml(o.status)}</span>)
            <select data-status-order="${o.id}">
                <option value="ожидает"${o.status === "ожидает" ? " selected" : ""}>ожидает</option>
                <option value="оплачен"${o.status === "оплачен" ? " selected" : ""}>оплачен</option>
                <option value="доставлен"${o.status === "доставлен" ? " selected" : ""}>доставлен</option>
                <option value="отменён"${o.status === "отменён" ? " selected" : ""}>отменён</option>
            </select>
         </div>`
    ).join("") : "<p class='muted'>Заказов нет.</p>";
}

document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("login-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
            const res = await apiSend("/api/auth/login", "POST", {
                username: document.getElementById("login-username").value,
                password: document.getElementById("login-password").value,
            });
            token = res.token;
            localStorage.setItem("admin_token", token);
            document.getElementById("login-block").hidden = true;
            document.getElementById("admin-panels").hidden = false;
            document.getElementById("who").textContent = "Вы вошли как: " + res.username;
            await loadAll();
        } catch (err) {
            showMsg("login-msg", err.message, false);
        }
    });

    document.getElementById("logout-btn").addEventListener("click", async () => {
        await apiSend("/api/auth/logout", "POST", {}, token).catch(() => {});
        localStorage.removeItem("admin_token");
        token = "";
        location.reload();
    });

    // Форма группы
    document.getElementById("band-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
            await apiSend("/api/band", "PUT", {
                name: document.getElementById("band-name").value,
                description: document.getElementById("band-desc").value,
                genre: document.getElementById("band-genre").value,
                founded: document.getElementById("band-founded").value,
            }, token);
            showMsg("band-msg", "Сохранено", true);
        } catch (err) { showMsg("band-msg", err.message, false); }
    });

    // Участники
    document.getElementById("member-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
            await apiSend("/api/band/members", "POST", {
                name: document.getElementById("member-name").value,
                role: document.getElementById("member-role").value,
            }, token);
            showMsg("member-msg", "Добавлено", true);
            await loadAll();
        } catch (err) { showMsg("member-msg", err.message, false); }
    });

    // Новости
    document.getElementById("news-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
            await apiSend("/api/news", "POST", {
                title: document.getElementById("news-title").value,
                text: document.getElementById("news-text").value,
            }, token);
            showMsg("news-msg", "Опубликовано", true);
            await loadAll();
        } catch (err) { showMsg("news-msg", err.message, false); }
    });

    // Мероприятия
    document.getElementById("event-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
            const res = await apiSend("/api/events", "POST", {
                title: document.getElementById("event-title").value,
                description: document.getElementById("event-desc").value,
                venue: document.getElementById("event-venue").value,
                event_date: document.getElementById("event-date").value,
            }, token);
            showMsg("event-msg", `Мероприятие №${res.id} создано`, true);
            await loadAll();
        } catch (err) { showMsg("event-msg", err.message, false); }
    });

    // Удаление (делегирование кликов)
    document.addEventListener("click", async (e) => {
        const btn = e.target.closest("button[data-del-member],button[data-del-news],button[data-del-event]");
        if (!btn) return;
        try {
            if (btn.dataset.delMember) await apiSend(`/api/band/members/${btn.dataset.delMember}`, "DELETE", {}, token);
            if (btn.dataset.delNews) await apiSend(`/api/news/${btn.dataset.delNews}`, "DELETE", {}, token);
            if (btn.dataset.delEvent) await apiSend(`/api/events/${btn.dataset.delEvent}`, "DELETE", {}, token);
            await loadAll();
        } catch (err) { alert(err.message); }
    });

    // Статус заказа
    document.addEventListener("change", async (e) => {
        const sel = e.target.closest("select[data-status-order]");
        if (!sel) return;
        try {
            await apiSend(`/api/events/admin/orders/${sel.dataset.statusOrder}`, "PUT",
                { status: sel.value }, token);
            await loadOrders();
        } catch (err) { alert(err.message); }
    });

    // Загрузка медиа (multipart)
    document.getElementById("media-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        const form = new FormData();
        form.append("file", document.getElementById("media-file").files[0]);
        form.append("title", document.getElementById("media-title").value);
        form.append("description", document.getElementById("media-desc").value);
        form.append("kind", document.getElementById("media-kind").value);
        const res = await fetch("/api/media", {
            method: "POST",
            headers: { "X-Token": token },
            body: form,
        });
        const data = await res.json().catch(() => ({}));
        if (res.ok) {
            showMsg("media-msg", `Материал №${data.id} загружен`, true);
            document.getElementById("media-form").reset();
        } else {
            showMsg("media-msg", data.detail || "Ошибка: " + res.status, false);
        }
    });

    // Автологин при наличии токена
    if (token) {
        fetch("/api/auth/me", { headers: { "X-Token": token } })
            .then((res) => res.ok ? res.json() : Promise.reject())
            .then((me) => {
                document.getElementById("login-block").hidden = true;
                document.getElementById("admin-panels").hidden = false;
                document.getElementById("who").textContent = "Вы вошли как: " + me.username;
                loadAll();
            })
            .catch(() => {
                localStorage.removeItem("admin_token");
                token = "";
            });
    }
});
