"use strict";
const byId = id => document.getElementById(id);
const model = { incidents: [], selected: null, busy: false };
const transitions = {
    detected: ["acknowledged"],
    acknowledged: ["mitigating", "resolved"],
    mitigating: ["resolved"],
    resolved: ["mitigating"],
    reviewed: []
};
async function request(path, method = "GET", body = undefined) {
    const params = {method};
    if (body !== undefined) {
        params.body = JSON.stringify(body);
        params.headers = {"Content-Type": "application/json"};
    }
    const response = await fetch(path, params);
    const result = await response.json();
    if (!response.ok) {
        const message = Array.isArray(result.detail)
            ? result.detail.map(item => item.msg).join("; ")
            : result.detail;
        throw new Error(message || "Request failed");
    }
    return result;
}
function node(tag, text, className) {
    const element = document.createElement(tag);
    element.textContent = text;
    if (className) element.className = className;
    return element;
}
function metric(label, value) {
    const box = node("div", "", "metric");
    box.append(node("small", label), node("strong", String(value ?? "—")));
    return box;
}
function elapsed(seconds) {
    if (seconds === null) return "—";
    if (seconds < 60) return seconds + " s";
    if (seconds < 3600) return (seconds / 60).toFixed(1) + " min";
    return (seconds / 3600).toFixed(1) + " hours";
}
function date(value) {
    return new Date(value).toLocaleString();
}
function formData(form) {
    return Object.fromEntries(new FormData(form));
}
function renderRegister() {
    const query = byId("search").value.toLowerCase();
    const status = byId("statusFilter").value;
    const rows = model.incidents.filter(item =>
        (!status || item.status === status) &&
        [item.title, item.service, item.severity].join(" ").toLowerCase().includes(query)
    );
    const children = rows.map(item => {
        const button = node("button", item.title);
        button.setAttribute("aria-current", String(model.selected?.id === item.id));
        button.append(node("small", item.service + " · " + item.severity + " · " + item.status));
        button.addEventListener("click", () => perform(async () => {
            model.selected = await request("/api/incidents/" + item.id);
            render();
        }));
        return button;
    });
    byId("register").replaceChildren(...children);
    if (!children.length) byId("register").append(node("p", "No matching incidents"));
}
function renderEvidence(item) {
    const panel = byId("evidence");
    panel.hidden = !item.evidence;
    if (!item.evidence) return;
    const {run_id, digest, summary} = item.evidence;
    panel.replaceChildren(
        node("h3", "Recorded simulation evidence"),
        node("p", "Run #" + run_id + " · " + summary.completed + " completed / " + summary.arrived + " arrived"),
        node("p", "Digest: " + digest)
    );
}
function renderTimeline(item) {
    const entries = item.timeline.map(entry => {
        const li = node("li", "");
        li.append(node("time", date(entry.happened)), node("strong", entry.category), node("p", entry.message));
        return li;
    });
    byId("timeline").replaceChildren(...entries);
}
function renderActions(item) {
    const rows = item.actions.map(action => {
        const row = node("div", "", "action-row");
        const description = node("div", "");
        const overdue = !action.completed && Date.parse(action.due) < Date.now();
        description.append(
            node("strong", action.title),
            node("small", action.assignee + " · Due " + date(action.due), overdue ? "late" : ""),
            node("small", action.completed ? "Completed " + date(action.completed) : overdue ? "Overdue" : "Open")
        );
        const button = node("button", action.completed ? "Reopen" : "Complete");
        button.addEventListener("click", () => update("/actions/" + action.id, {done: !action.completed}, "PUT"));
        row.append(description, button);
        return row;
    });
    byId("actions").replaceChildren(...rows);
    if (!rows.length) byId("actions").append(node("p", "No corrective actions yet"));
}
function renderReview(item) {
    byId("reviewPanel").hidden = !["resolved", "reviewed"].includes(item.status);
    byId("review").hidden = Boolean(item.postmortem);
    const published = byId("published");
    published.replaceChildren();
    if (item.postmortem) {
        for (const [field, label] of Object.entries({cause: "Root cause", prevention: "Prevention", lessons: "Lessons learned"})) {
            published.append(node("h3", label), node("p", item.postmortem[field], "preserve"));
        }
    }
}
function render() {
    renderRegister();
    const item = model.selected;
    byId("detail").hidden = !item;
    byId("empty").hidden = !!item;
    if (!item) return;
    byId("title").textContent = item.title;
    byId("subtitle").textContent = item.service + " · " + item.severity + " · " + item.status;
    byId("impact").textContent = item.impact;
    byId("times").replaceChildren(metric("Acknowledgement time", elapsed(item.seconds_to_acknowledge)),
        metric("Resolution time", elapsed(item.seconds_to_resolve)));
    const allowed = transitions[item.status];
    byId("nextStatus").replaceChildren(...allowed.map(value => new Option(value, value)));
    byId("transition").hidden = !allowed.length;
    renderEvidence(item);
    renderTimeline(item);
    renderActions(item);
    renderReview(item);
}
async function refresh() {
    const [items, stats] = await Promise.all([request("/api/incidents"), request("/api/incidents/stats")]);
    model.incidents = items;
    byId("stats").replaceChildren(
        metric("Incidents", stats.total),
        metric("Open actions", stats.open_actions),
        metric("Overdue", stats.overdue_actions),
        metric("Mean acknowledgement", elapsed(stats.mean_ack_seconds)),
        metric("Mean resolution", elapsed(stats.mean_resolve_seconds))
    );
    render();
}
async function perform(operation) {
    if (model.busy) return;
    model.busy = true;
    byId("notification").textContent = "";
    try {
        await operation();
    } catch (error) {
        byId("notification").textContent = error.message;
    } finally {
        model.busy = false;
    }
}
function update(suffix, body, method = "POST") {
    return perform(async () => {
        if (!model.selected) return;
        const id = model.selected.id;
        model.selected = await request("/api/incidents/" + id + suffix, method, {...body, revision: model.selected.revision});
        await refresh();
    });
}
for (const [id, suffix] of Object.entries({transition:"/transition", note:"/notes", action:"/actions", review:"/review"})) {
    byId(id).addEventListener("submit", event => {
        event.preventDefault();
        const values = formData(event.currentTarget);
        if (id === "action") values.due_hours = Number(values.due_hours);
        update(suffix, values);
    });
}
byId("create").addEventListener("submit", event => {
    event.preventDefault();
    const form = event.currentTarget;
    const values = formData(form);
    values.result_id = values.result_id ? Number(values.result_id) : null;
    perform(async () => {
        model.selected = await request("/api/incidents", "POST", values);
        form.reset();
        await refresh();
    });
});
byId("search").addEventListener("input", renderRegister);
byId("statusFilter").addEventListener("change", renderRegister);
byId("remove").addEventListener("click", () => perform(async () => {
    const item = model.selected;
    if (!item || !confirm("Permanently delete this incident and its timeline?")) return;
    await request("/api/incidents/" + item.id + "?revision=" + item.revision, "DELETE");
    model.selected = null;
    await refresh();
}));
byId("export").addEventListener("click", () => {
    if (!model.selected) return;
    const blob = new Blob([JSON.stringify(model.selected, null, 2)], {type: "application/json"});
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "incident-" + model.selected.id + ".json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
});
perform(async () => {
    const runs = await request("/api/eventlab/results");
    for (const run of runs) byId("results").append(new Option("Run #" + run.id + " (" + run.created + ")", run.id));
    await refresh();
});
