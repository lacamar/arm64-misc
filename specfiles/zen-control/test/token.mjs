import { createRequire } from "node:module";
import { readFileSync, statSync } from "node:fs";
import { resolve } from "node:path";

const { WebSocket } = createRequire(resolve(process.argv[2]) + "/package.json")("ws");
const token = readFileSync(`${process.env.XDG_RUNTIME_DIR}/zen-control/token`, "utf8");

function handshake(path) {
  return new Promise((done) => {
    const ws = new WebSocket(`ws://127.0.0.1:17373${path}`);
    ws.on("unexpected-response", (_, res) => { done(res.statusCode); ws.terminate(); });
    ws.on("upgrade", (res) => { done(res.statusCode); ws.close(); });
    ws.on("error", () => {});
  });
}

export default async function (call) {
  const cases = [
    ["/ctl", 401], ["/ctl?token=wrong", 401], [`/ctl?token=${token}`, 101],
    ["/ext", 401], ["/ext?token=wrong", 401], [`/ext?token=${token}`, 101],
  ];
  if ((statSync(`${process.env.XDG_RUNTIME_DIR}/zen-control/token`).mode & 0o777) !== 0o600) throw new Error("token file is not 0600");
  if (!(await call("browser_status", {}, true)).includes('"connected": true')) throw new Error("extension did not connect with the token");
  for (const [path, want] of cases) {
    const got = await handshake(path);
    console.log(`${got === want ? "PASS" : "FAIL"} ${path.replace(token, "<token>")} ${got}`);
    if (got !== want) process.exitCode = 1;
  }
}
