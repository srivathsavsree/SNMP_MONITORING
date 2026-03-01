let currentDevice = null;
let chart = null;

function toNumber(value, fallback = 0) {
    const num = Number(value);
    return Number.isFinite(num) ? num : fallback;
}

function formatMB(bytes) {
    const mb = toNumber(bytes) / (1024 * 1024);
    return Number.isFinite(mb) ? mb.toFixed(2) : "-";
}

function formatMbps(bps) {
    const mbps = toNumber(bps) / 1_000_000;
    return Number.isFinite(mbps) ? mbps.toFixed(2) : "-";
}

function formatUptime(seconds) {
    const total = Math.max(0, Math.floor(toNumber(seconds)));
    const hrs = Math.floor(total / 3600);
    const mins = Math.floor((total % 3600) / 60);
    const secs = total % 60;
    return `${hrs}h ${mins}m ${secs}s`;
}

function formatTimestamp(value) {
    const dt = new Date(value);
    return Number.isNaN(dt.getTime()) ? "-" : dt.toLocaleString();
}

async function loadDevices() {
    const res = await fetch('/api/devices');
    const devices = await res.json();

    const select = document.getElementById('deviceSelect');
    select.innerHTML = '';

    devices.forEach(d => {
        const opt = document.createElement('option');
        opt.value = d;
        opt.textContent = d;
        select.appendChild(opt);
    });

    if (devices.length > 0) {
        currentDevice = devices[0];
        select.value = currentDevice;
        await loadLatest();
        await loadHistory();
    }
}

async function loadLatest() {
    if (!currentDevice) return;

    const res = await fetch(`/api/latest/${currentDevice}`);
    const latest = await res.json();

    if (!latest || Object.keys(latest).length === 0) return;

    document.getElementById('device').innerText = latest.device ?? currentDevice ?? "-";
    document.getElementById('ip').innerText = latest.ip ?? "-";

    document.getElementById('status').innerText =
        latest.alerts?.includes("DEVICE DOWN") ? "DOWN" : "ONLINE";

    document.getElementById('prediction').innerText = latest.prediction ?? "-";

    document.getElementById('cpu').innerText = toNumber(latest.CPU_Utilization).toFixed(0);
    document.getElementById('memory').innerText = formatMB(latest.Memory_Used);
    document.getElementById('temp').innerText = toNumber(latest.Temperature).toFixed(0);
    document.getElementById('uptime').innerText = formatUptime(latest.uptime);
    document.getElementById('inTraffic').innerText = formatMbps(latest.ifInOctets_bps);
    document.getElementById('outTraffic').innerText = formatMbps(latest.ifOutOctets_bps);
    document.getElementById('inErrors').innerText = latest.ifInErrors ?? "-";
    document.getElementById('outErrors').innerText = latest.ifOutErrors ?? "-";
    document.getElementById('alerts').innerText =
        latest.alerts?.length ? latest.alerts.join(", ") : "None";
    document.getElementById('lastSeen').innerText = formatTimestamp(latest.timestamp);
}

async function loadHistory() {
    if (!currentDevice) return;

    const res = await fetch(`/api/history/${currentDevice}?limit=60`);
    const docs = await res.json();

    if (!docs.length) return;

    drawChart(docs.reverse());
}

function drawChart(docs) {
    const labels = docs.map(d => new Date(d.timestamp).toLocaleTimeString());
    const inData = docs.map(d => toNumber(d.ifInOctets_bps) / 1_000_000);
    const outData = docs.map(d => toNumber(d.ifOutOctets_bps) / 1_000_000);

    const ctx = document.getElementById('trafficChart').getContext('2d');

    if (chart) chart.destroy();

    chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels,
            datasets: [
                { label: 'In Traffic (Mbps)', data: inData },
                { label: 'Out Traffic (Mbps)', data: outData }
            ]
        }
    });
}

document.addEventListener('DOMContentLoaded', () => {
    loadDevices();
    document.getElementById('deviceSelect').addEventListener('change', e => {
        currentDevice = e.target.value;
        loadLatest();
        loadHistory();
    });
    setInterval(loadLatest, 5000);
});
