import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

const W = resolve(process.argv[2]), req = createRequire(W + "/package.json");
const { WebSocket } = req("ws");
const { Client } = req("@modelcontextprotocol/sdk/client/index.js");
const { StdioClientTransport } = req("@modelcontextprotocol/sdk/client/stdio.js");
const token = readFileSync(`${process.env.XDG_RUNTIME_DIR}/zen-control/token`, "utf8");
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const within = (p, ms) => Promise.race([p, sleep(ms).then(() => `no reply within ${ms} ms`)]);

function kickExtension() {
  const ws = new WebSocket(`ws://127.0.0.1:17373/ext?token=${token}`);
  ws.on("error", () => {});
  ws.on("open", () => setTimeout(() => ws.close(), 2000));
}

async function waitConnected(call) {
  for (let i = 0; i < 60; i++) {
    const out = await call("browser_status", {}, true);
    if (out.includes('"connected": true')) return out;
    await sleep(500);
  }
  throw new Error("extension did not reconnect");
}

function check(name, got, started) {
  const ms = Date.now() - started;
  const ok = String(got).includes("Extension disconnected") && ms < 10000;
  console.log(`${ok ? "PASS" : "FAIL"} ${name}: ${got} (${ms} ms)`);
  if (!ok) process.exitCode = 1;
}

export default async function (call) {
  const tabId = JSON.parse(await call("tab_new", { url: "http://127.0.0.1:8000/input.html" })).id;
  const waitArgs = { selector: "#never-present", timeout: 30000, tabId };

  const ctl = new WebSocket(`ws://127.0.0.1:17373/ctl?token=${token}`);
  await new Promise((r) => ctl.on("open", r));
  const reply = new Promise((r) => ctl.on("message", (d) => { const m = JSON.parse(d); if (m.id === "disc-1") r(m.ok ? `ok ${JSON.stringify(m.result)}` : m.error); }));
  ctl.send(JSON.stringify({ type: "cmd", id: "disc-1", cmd: "wait_for", args: waitArgs }));
  await sleep(500);
  let started = Date.now();
  kickExtension();
  check("ctl wait_for", await within(reply, 15000), started);
  ctl.close();

  await sleep(2500);
  await waitConnected(call);

  const proxy = new Client({ name: "proxy-harness", version: "0" });
  await proxy.connect(new StdioClientTransport({ command: "node", args: [W + "/server/index.js"], stderr: "ignore", env: process.env }));
  const proxyCall = async (name, args) => (await proxy.callTool({ name, arguments: args })).content.map((c) => c.text).join("\n");
  const status = await waitConnected(proxyCall);
  if (!status.includes('"mode": "proxy"')) throw new Error(`second MCP server is not a proxy: ${status}`);
  const result = proxyCall("wait_for", waitArgs);
  await sleep(500);
  started = Date.now();
  kickExtension();
  check("MCP proxy wait_for", await within(result, 15000), started);
  await proxy.close();
}
