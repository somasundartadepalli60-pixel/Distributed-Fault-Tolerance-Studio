"use strict";
const el = id => document.getElementById(id);
let result = null;
let running = false;
const number = value => Number(value).toLocaleString(undefined, {maximumFractionDigits: 3});
const percent = value => number(value * 100) + "%";
function make(tag, content) {
    const node = document.createElement(tag);
    node.textContent = content;
    return node;
}
function table(parent, headings, items) {
    const output = document.createElement("table");
    const head = output.createTHead().insertRow();
    for (const heading of headings) head.append(make("th", heading));
    const body = output.createTBody();
    for (const values of items) {
        const row = body.insertRow();
        for (const value of values) row.append(make("td", value));
    }
    parent.replaceChildren(output);
}
function getPlan() {
    const plan = JSON.parse(el("plan").value);
    if (!Array.isArray(plan.candidates) || !Array.isArray(plan.experiment?.services)) {
        throw new Error("Study must contain candidates and experiment services");
    }
    return plan;
}
function updateSelectors() {
    const plan = getPlan();
    el("service").replaceChildren(...plan.experiment.services.map(service => new Option(service.name, service.name)));
    el("variant").replaceChildren(...plan.candidates.map(candidate => new Option(candidate.name, candidate.name)));
}
function setPlan(plan) {
    el("plan").value = JSON.stringify(plan, null, 2);
    updateSelectors();
    el("preview").replaceChildren();
}
async function api(path, body) {
    const options = body === undefined ? {} : {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify(body)
    };
    const response = await fetch("/api/planner/" + path, options);
    const data = await response.json();
    if (!response.ok) {
        const message = Array.isArray(data.detail) ? data.detail.map(error => error.msg).join("; ") : data.detail;
        throw new Error(message || "Request failed");
    }
    return data;
}
async function operation(callback) {
    if (running) return;
    running = true;
    for (const id of ["execute", "validate", "example"]) el(id).disabled = true;
    el("message").textContent = "Working…";
    try {
        await callback();
        el("message").textContent = "Ready";
    } catch (error) {
        el("message").textContent = error.message;
    } finally {
        running = false;
        for (const id of ["execute", "validate", "example"]) el(id).disabled = false;
    }
}
function renderValidation(data) {
    table(el("preview"), ["Candidate", "Load multiplier", "Planned requests", "Initial replicas"],
        data.configurations.map(item => [item.candidate, item.factor, item.planned_requests, item.initial_replicas]));
    el("preview").prepend(make("p", data.runs + " simulation runs are planned."));
}
function renderRanking() {
    const rows = result.candidates.map(item => [
        item.candidate, item.feasible ? "Meets objectives" : item.passed_runs + "/" + item.runs + " pass",
        number(item.mean_cost), percent(item.worst_availability),
        percent(item.worst_slo), number(item.worst_p95_ms),
        result.pareto_frontier.includes(item.candidate) ? "Yes" : "No"
    ]);
    table(el("ranking"), ["Candidate", "Constraint status", "Mean hourly cost", "Worst availability",
        "Worst SLO", "Worst p95 (ms)", "Pareto efficient"], rows);
}
function renderChart() {
    const rows = result.candidates.map(item => {
        const row = make("div", "");
        row.className = "chart-row";
        const bar = document.createElement("progress");
        bar.className = "chart-bar";
        bar.max = 1;
        bar.value = item.worst_availability;
        bar.setAttribute("aria-label", item.candidate + " availability");
        row.append(make("span", item.candidate), bar, make("strong", percent(item.worst_availability)));
        return row;
    });
    el("chart").replaceChildren(...rows);
}
function renderRuns() {
    const candidate = result?.candidates.find(row => row.candidate === el("inspect").value);
    if (!candidate) return;
    table(el("runs"), ["Load", "Seed", "Availability", "SLO", "p95 (ms)", "Hourly cost", "Failed objectives"],
        candidate.details.map(row => [
            row.factor, row.seed, percent(row.metrics.availability), percent(row.metrics.slo_success),
            number(row.metrics.p95_ms), number(row.metrics.hourly_cost),
            row.violations.map(problem => problem.metric).join(", ") || "None"
        ]));
    renderPressure(candidate);
    const failures = Object.entries(candidate.constraint_violations);
    el("failures").replaceChildren(make("h3", "Constraint failure frequency"));
    if (!failures.length) el("failures").append(make("p", "No constraint violations."));
    else {
        const list = document.createElement("ul");
        for (const [metric, count] of failures) list.append(make("li", metric + ": " + count + " runs"));
        el("failures").append(list);
    }
}
function renderPressure(candidate) {
    const rows = candidate.service_pressure.map(service => [
        service.service,
        number(service.max_average_queue),
        service.peak_queue,
        service.peak_open_breakers,
        percent(service.worst_saturation),
        percent(service.worst_unavailability),
        service.worst_worker_utilization === null
            ? "Unavailable"
            : percent(service.worst_worker_utilization)
    ]);
    table(el("pressure"), [
        "Service", "Max average queue", "Peak queue", "Peak open breakers",
        "Worst saturation", "Worst unavailable fraction", "Peak utilization"
    ], rows);
    el("pressure").append(make("p", "Metrics are based on the simulation sampling interval, not continuous measurement."));
}
function renderReport() {
    el("report").hidden = false;
    el("overview").replaceChildren(
        make("p", "Completed " + result.runs + " runs."),
        make("p", result.recommendation ? "Recommended: " + result.recommendation :
            "No candidate met all objectives. Closest: " + result.closest_candidate)
    );
    renderRanking();
    renderChart();
    table(el("loads"), ["Candidate", "Load factor", "Passing seeds", "Mean availability", "Hourly cost", "Worst p95"],
        result.load_comparison.map(row => [
            row.candidate, row.factor, row.passed + "/" + row.runs, percent(row.availability),
            number(row.mean_cost), number(row.max_p95)
        ]));
    el("inspect").replaceChildren(...result.candidates.map(item => new Option(item.candidate, item.candidate)));
    renderRuns();
    el("costBasis").textContent = result.cost_basis;
}
function download(name, content, type) {
    const url = URL.createObjectURL(new Blob([content], {type}));
    const anchor = document.createElement("a");
    anchor.download = name;
    anchor.href = url;
    anchor.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
}
function csvCell(value) {
    let string = String(value ?? "");
    if (/^[=+@-]/.test(string)) string = "'" + string;
    return '"' + string.replaceAll('"', '""') + '"';
}
function exportCsv() {
    if (!result) return;
    const rows = [["candidate","load","seed","availability","slo_success","p95_ms","hourly_cost","passed"]];
    for (const candidate of result.candidates) {
        for (const row of candidate.details) {
            rows.push([candidate.candidate, row.factor, row.seed, row.metrics.availability,
                row.metrics.slo_success, row.metrics.p95_ms, row.metrics.hourly_cost, row.passed]);
        }
    }
    download("capacity-runs.csv", rows.map(row => row.map(csvCell).join(",")).join("\r\n"), "text/csv");
}
el("example").addEventListener("click", () => operation(async () => setPlan(await api("example"))));
el("plan").addEventListener("change", () => {
    try { updateSelectors(); } catch (error) { el("message").textContent = error.message; }
});
el("validate").addEventListener("click", () => operation(async () => renderValidation(await api("validate", getPlan()))));
el("execute").addEventListener("click", () => operation(async () => {
    result = await api("execute", getPlan());
    renderReport();
}));
el("candidate").addEventListener("submit", event => {
    event.preventDefault();
    operation(async () => {
        const plan = getPlan();
        const values = Object.fromEntries(new FormData(event.currentTarget));
        if (plan.candidates.some(item => item.name === values.name)) throw new Error("Use a different candidate name.");
        const override = value => value === "" ? {} : {[values.service]: Number(value)};
        plan.candidates.push({
            name: values.name,
            workers: override(values.workers),
            replicas: override(values.replicas),
            queue_limits: override(values.queue),
            fixed_size: values.fixed === "on",
            hourly_replica_cost: Number(values.replicaCost),
            hourly_worker_cost: Number(values.workerCost)
        });
        setPlan(plan);
    });
});
el("remove").addEventListener("click", () => operation(async () => {
    const plan = getPlan();
    if (plan.candidates.length <= 1) throw new Error("Keep at least one candidate.");
    plan.candidates = plan.candidates.filter(item => item.name !== el("variant").value);
    setPlan(plan);
}));
el("inspect").addEventListener("change", renderRuns);
el("downloadPlan").addEventListener("click", () => operation(async () =>
    download("capacity-plan.json", JSON.stringify(getPlan(), null, 2), "application/json")));
el("downloadResults").addEventListener("click", () => {
    if (result) download("capacity-study.json", JSON.stringify(result, null, 2), "application/json");
});
el("downloadCsv").addEventListener("click", exportCsv);
operation(async () => setPlan(await api("example")));
