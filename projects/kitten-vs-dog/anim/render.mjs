// node render.mjs <out-folder> : draws frames 43..657 (24 fps) with 4 browser pages in parallel
import { startStaticServer } from "../../../core/render/server.mjs"; import { launchHeadlessBrowser } from "../../../core/render/browser.mjs";
const out = process.argv[2], srv = await startStaticServer({}), base = srv.url || srv.baseUrl || `http://127.0.0.1:${srv.port}`, A = 43, B = 658, N = 4; let next = A;
await Promise.all(Array.from({ length: N }, async () => { const b = await launchHeadlessBrowser(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on("pageerror", (e) => console.log("ERR", e.message)); await p.goto(base + "/projects/kitten-vs-dog/anim/index.html?aspect=9:16&capture=1"); await p.waitForFunction(() => window.seekTo);
  while (next < B) { const i = next++; await p.evaluate((t) => window.seekTo(t), i / 24 + .0001); await p.screenshot({ path: `${out}/${String(i).padStart(4, "0")}.jpg`, type: "jpeg", quality: 95 }); } await b.close(); }));
process.exit(0);
