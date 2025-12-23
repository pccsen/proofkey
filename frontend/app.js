const api = (path) => `/api${path}`;
const logEl = document.getElementById("log");
const healthEl = document.getElementById("health");
const statusDot = document.querySelector(".dot");

const log = (msg) => {
  const time = new Date().toLocaleTimeString();
  logEl.textContent = `[${time}] ${msg}\n` + logEl.textContent;
};

async function call(method, url, body) {
  const res = await fetch(url, {
    method,
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || res.statusText);
  }
  return res.json();
}

async function checkHealth() {
  try {
    const data = await call("GET", api("/health"));
    healthEl.textContent = data.status || "ok";
    statusDot.style.background = "#22c55e";
    statusDot.style.boxShadow = "0 0 12px rgba(34,197,94,0.8)";
  } catch (e) {
    healthEl.textContent = "down";
    statusDot.style.background = "#f87171";
    statusDot.style.boxShadow = "0 0 12px rgba(248,113,113,0.8)";
  }
}

document.getElementById("registerBtn").addEventListener("click", async () => {
  const wallet = document.getElementById("wallet").value.trim();
  const status = document.getElementById("registerStatus");
  status.textContent = "Processing...";
  try {
    const data = await call("POST", api("/users/register"), { wallet_address: wallet });
    status.textContent = `Registered user #${data.id}`;
    log(`Wallet registered: ${data.wallet_address}`);
  } catch (e) {
    status.textContent = e.message;
    log(`Register error: ${e.message}`);
  }
});

document.getElementById("requestBtn").addEventListener("click", async () => {
  const wallet = document.getElementById("reqWallet").value.trim();
  const action = document.getElementById("action").value.trim();
  const service = document.getElementById("service").value.trim();
  const ttl = parseInt(document.getElementById("ttl").value, 10) || 600;
  const status = document.getElementById("requestStatus");
  status.textContent = "Processing...";
  try {
    const data = await call("POST", api("/access/request"), {
      wallet_address: wallet,
      action,
      service,
      ttl_seconds: ttl,
    });
    status.textContent = `Request #${data.id} -> ${data.status}`;
    log(`Access requested: id=${data.id} action=${action} service=${service}`);
  } catch (e) {
    status.textContent = e.message;
    log(`Request error: ${e.message}`);
  }
});

document.getElementById("verifyBtn").addEventListener("click", async () => {
  const reqId = parseInt(document.getElementById("reqId").value, 10);
  const payload = document.getElementById("payload").value.trim();
  const status = document.getElementById("verifyStatus");
  status.textContent = "Processing...";
  try {
    const data = await call("POST", api("/access/verify"), {
      request_id: reqId,
      proof_payload: payload,
    });
    status.textContent = `Status: ${data.status} (PoU=${data.pou_valid})`;
    log(`Verify: id=${reqId} -> ${data.status} pou=${data.pou_valid}`);
  } catch (e) {
    status.textContent = e.message;
    log(`Verify error: ${e.message}`);
  }
});

checkHealth();
setInterval(checkHealth, 10000);

