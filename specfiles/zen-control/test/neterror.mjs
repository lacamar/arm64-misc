export default async (call) => {
  const expect = async (p, want, not) => { const out = String(await p); if (out.includes(want) === !!not) console.log(`FAIL: expected ${not ? "no " : ""}${JSON.stringify(want)}`); return out; };
  const t = JSON.parse(await call("tab_new", { url: "http://127.0.0.1:8000/input.html" })).id;
  await expect(call("navigate", { tabId: t, url: "http://127.0.0.1:8001/" }), "browser error page (connectionFailure)");
  await expect(call("click", { tabId: t, x: 10, y: 10 }), "browser error page (connectionFailure)");
  await expect(call("get_text", { tabId: t }), "browser error page (connectionFailure)");
  await expect(call("press_key", { tabId: t, key: "a" }), "browser error page (connectionFailure)");
  await expect(call("reload", { tabId: t }), "browser error page (connectionFailure)");
  await expect(call("navigate", { tabId: t, url: "http://127.0.0.1:8000/input.html" }), "error page", true);
  await expect(call("tab_new", { url: "http://127.0.0.1:8001/" }), "browser error page (connectionFailure)");
  await expect(call("get_text", { tabId: t }), "Main title");
  await expect(call("click", { tabId: t, x: 10, y: 10 }), "error page", true);
};
