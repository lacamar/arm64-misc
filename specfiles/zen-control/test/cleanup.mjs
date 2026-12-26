import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

const { WebSocket } = createRequire(resolve(process.argv[2]) + "/package.json")("ws");
const token = readFileSync(`${process.env.XDG_RUNTIME_DIR}/zen-control/token`, "utf8");
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const page = "http://127.0.0.1:8000/input.html";

async function session(sid) {
  const ws = new WebSocket(`ws://127.0.0.1:17373/ctl?token=${token}`);
  await new Promise((r) => ws.on("open", r));
  let n = 0;
  const send = (cmd, args = {}) => new Promise((done, fail) => {
    const id = `${sid}-${++n}`;
    ws.on("message", function f(d) { const m = JSON.parse(d); if (m.id === id) { ws.off("message", f); m.ok ? done(m.result) : fail(new Error(`${cmd}: ${m.error}`)); } });
    ws.send(JSON.stringify({ type: "cmd", id, cmd, args, sid }));
  });
  ws.send(JSON.stringify({ type: "hello", sid }));
  return { send, close: () => ws.close() };
}

export default async (call, raw) => {
  const check = (name, ok) => { console.log(`${ok ? "PASS" : "FAIL"} ${name}`); if (!ok) process.exitCode = 1; };
  const ids = async () => (await raw("zen_tabs")).map((t) => t.id);
  const folders = () => raw("zen_folders");
  const user = await raw("tab_new", { url: page, folder: "User" });
  const a = await session("a"), b = await session("b"), c = await session("c");
  const plain = await a.send("tab_new", { url: page, folder: "Claude · plain" });
  await a.send("get_text", { tabId: user.id });
  const form = await b.send("tab_new", { url: page, folder: "Claude · form" });
  await raw("zen_exec", { tabId: form.id, code: `(() => { const i = document.createElement("input"); document.body.append(i); i.value = "draft"; i.dispatchEvent(new Event("input", { bubbles: true })); })()` });
  const spare = await b.send("tab_new", { url: page, folder: "Claude · form" });
  const live = await c.send("tab_new", { url: page, folder: "Claude · live" });
  check("folders exist", (await folders()).length === 4);
  a.close(); b.close(); c.close();
  await sleep(3000);
  const again = await session("c");
  await sleep(10000);
  let open = await ids();
  check("ended session tab closed", !open.includes(plain.id) && !open.includes(spare.id));
  check("tab with unsent input kept", open.includes(form.id));
  check("tab the session did not open kept", open.includes(user.id));
  check("reconnected session kept", open.includes(live.id));
  check("empty folder deleted, others kept", JSON.stringify((await folders()).sort()) === JSON.stringify(["Claude · form", "Claude · live", "User"]));
  await again.send("tab_close", { tabId: live.id });
  await raw("tab_close", { tabId: user.id });
  await sleep(1500);
  check("folder deleted after last tab_close, user folder kept", JSON.stringify((await folders()).sort()) === JSON.stringify(["Claude · form", "User"]));
};
