// Contact sheet for review: node sheet.mjs <16:9|9:16> <out.png> [t1,t2,...]
import { startStaticServer, REPO_ROOT } from "../../core/render/server.mjs";
import { launchHeadlessBrowser } from "../../core/render/browser.mjs";
import { execFileSync } from "node:child_process"; import fs from "node:fs"; import os from "node:os"; import path from "node:path";
const [asp, out, ts] = process.argv.slice(2), P = asp === "9:16", d = fs.mkdtempSync(path.join(os.tmpdir(), "sheet-"));
const tl = JSON.parse(fs.readFileSync(new URL("timeline.json", import.meta.url)));
const times = ts ? ts.split(",").map(Number) : tl.scenes.flatMap(s => [.35, .7, 1].map(u => s.start + .25 + (s.end - s.start) * u));
const srv = await startStaticServer({ rootDir: REPO_ROOT }), b = await launchHeadlessBrowser();
const pg = await (await b.newContext({ viewport: P ? { width: 1080, height: 1920 } : { width: 1920, height: 1080 } })).newPage();
pg.on("pageerror", e => console.log("ERR", e.message));
await pg.goto(`${srv.baseUrl}/projects/one-hour-channel/index.html?aspect=${asp}&capture=1`); await pg.waitForFunction(() => window.READY, null, { timeout: 15000 });
for (const [i, t] of times.entries()) { await pg.evaluate(t => window.seekTo(t), t); await pg.screenshot({ path: `${d}/${String(i).padStart(3, "0")}.jpg`, type: "jpeg", quality: 85 }); }
await b.close(); await srv.close();
const cols = P ? 9 : 4;
execFileSync("ffmpeg", ["-v", "error", "-y", "-i", `${d}/%03d.jpg`, "-vf", `scale=${P ? 270 : 560}:-1,tile=${cols}x${Math.ceil(times.length / cols)}:padding=6`, "-frames:v", "1", "-update", "1", out]);
