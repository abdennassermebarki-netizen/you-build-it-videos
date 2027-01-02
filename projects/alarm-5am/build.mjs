#!/usr/bin/env node
// Builds the finished film: node projects/alarm-5am/build.mjs [9:16|16:9]
// Needs out/voice.wav (see cut.py), ffmpeg, and python3 with numpy + scipy (or PYTHON=/path/to/python).
import fs from "node:fs"; import path from "node:path"; import { execFileSync } from "node:child_process"; import { fileURLToPath } from "node:url";
import { startStaticServer } from "../../core/render/server.mjs"; import { launchHeadlessBrowser } from "../../core/render/browser.mjs"; import { renderExplainer } from "../../core/render/render-video.mjs";
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, "../.."), out = path.join(here, "out"), aspect = process.argv[2] || "9:16", FPS = 30, PARTS = 4;
const target = path.relative(root, path.join(here, "index.html")), py = process.env.PYTHON || "python3", ff = (...a) => execFileSync("ffmpeg", ["-v", "error", "-y", ...a], { stdio: "inherit" });
const srv = await startStaticServer({ rootDir: root }), b = await launchHeadlessBrowser(), pg = await b.newPage();
await pg.goto(`${srv.baseUrl}/${target}?capture=1`); await pg.waitForFunction(() => window.READY === true);
const { events, dur } = await pg.evaluate(() => ({ events: window.EV, dur: window.DUR })); await b.close(); await srv.close();
const L = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(here, "timeline.json"))).lines.map((l) => [l.id, l]));
const ev = path.join(out, "events.json"), mix = path.join(out, "mix.wav"), snd = path.join(out, "sound.wav"); fs.writeFileSync(ev, JSON.stringify(events));
const audio = async () => {
  execFileSync(py, [path.join(root, "core/audio/mix_master.py"), "--duration", String(dur), "--bgm", "bento_warm", "--bgm-gain", "0.2", "--events-json", ev, "--voice", path.join(out, "voice.wav"), "--out", mix], { stdio: "inherit" });
  // the bell before the first line, and three beeps when the other machines turn up
  const beep = (l, f) => l.start + (l.end - l.start) * f, on = [0.6, 0.72, 0.86].map((f) => `between(t,${beep(L.again, f)},${beep(L.again, f) + 0.16})`).join("+");
  ff("-i", mix, "-f", "lavfi", "-i", `aevalsrc='0.16*(sin(2*PI*1870*t)+0.6*sin(2*PI*2490*t)+0.4*sin(2*PI*3730*t))*(0.35+0.65*abs(sin(2*PI*13*t)))*between(t,0.02,${L.hello.start - 0.03})+0.09*sin(2*PI*2050*t)*(${on})':s=48000:d=${dur}`, "-filter_complex", `[0][1]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.84:level=0,atrim=0:${dur}`, snd);
};
const frames = Math.floor(dur * FPS), n = Math.ceil(frames / PARTS), parts = [...Array(PARTS).keys()].map((i) => path.join(out, `part${i}.mp4`));
await Promise.all(parts.map((outMp4, i) => renderExplainer({ target, aspect, fps: FPS, startTime: (i * n) / FPS, duration: Math.min(n, frames - i * n) / FPS, outMp4 })));
await audio(); const list = path.join(out, "parts.txt"); fs.writeFileSync(list, parts.map((p) => `file '${p}'`).join("\n"));
const film = path.join(out, `alarm-5am-${aspect.replace(":", "x")}.mp4`);
ff("-f", "concat", "-safe", "0", "-i", list, "-i", snd, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", String(frames / FPS), "-movflags", "+faststart", film);
[...parts, list, ev, mix, snd].forEach((f) => fs.rmSync(f)); console.log("built", film);
