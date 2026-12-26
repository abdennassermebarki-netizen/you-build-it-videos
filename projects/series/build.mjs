#!/usr/bin/env node
// Builds the finished film: node projects/series/build.mjs <project> <short|minute> [9:16|16:9]   (no music unless MUSIC=/path/to/125bpm.wav)
// Needs out/voice-<cut>.wav (see cut.py), ffmpeg, and python3 with numpy + scipy (or PYTHON=/path/to/python).
import fs from "node:fs"; import path from "node:path"; import { execFileSync } from "node:child_process"; import { fileURLToPath } from "node:url";
import { startStaticServer } from "../../core/render/server.mjs"; import { launchHeadlessBrowser } from "../../core/render/browser.mjs"; import { renderExplainer } from "../../core/render/render-video.mjs";
const kit = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(kit, "../.."), name = process.argv[2], here = path.join(root, "projects", name), out = path.join(here, "out"), cut = process.argv[3], aspect = process.argv[4] || "9:16", FPS = 30, PARTS = 4;
const target = path.relative(root, path.join(here, cut + ".html")), py = process.env.PYTHON || "python3", ff = (...a) => execFileSync("ffmpeg", ["-v", "error", "-y", ...a], { stdio: "inherit" });
const srv = await startStaticServer({ rootDir: root }), b = await launchHeadlessBrowser(), pg = await b.newPage();
await pg.goto(`${srv.baseUrl}/${target}?capture=1`); await pg.waitForFunction(() => window.READY === true);
const { events, dur } = await pg.evaluate(() => ({ events: window.EV, dur: window.DUR })); await b.close(); await srv.close();
const ev = path.join(out, `events-${cut}.json`), mix = path.join(out, `mix-${cut}.wav`), snd = path.join(out, `sound-${cut}.wav`); fs.writeFileSync(ev, JSON.stringify(events));
const audio = async () => { execFileSync(py, [path.join(kit, "sound.py"), ev, path.join(out, `voice-${cut}.wav`), process.env.MUSIC || "none", String(dur), mix], { stdio: "inherit" }); ff("-i", mix, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", snd); };
const frames = Math.floor(dur * FPS), n = Math.ceil(frames / PARTS), parts = [...Array(PARTS).keys()].map((i) => path.join(out, `${cut}-part${i}.mp4`));
await Promise.all(parts.map((outMp4, i) => renderExplainer({ target, aspect, fps: FPS, startTime: (i * n) / FPS, duration: Math.min(n, frames - i * n) / FPS, outMp4 })));
await audio(); const list = path.join(out, `parts-${cut}.txt`); fs.writeFileSync(list, parts.map((p) => `file '${p}'`).join("\n"));
const film = path.join(out, `${name}-${cut}-${aspect.replace(":", "x")}.mp4`);
ff("-f", "concat", "-safe", "0", "-i", list, "-i", snd, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", String(frames / FPS), "-movflags", "+faststart", film);
[...parts, list, ev, mix, snd].forEach((f) => fs.rmSync(f)); console.log("built", film);
