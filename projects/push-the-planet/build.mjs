#!/usr/bin/env node
// Builds the finished film: node projects/push-the-planet/build.mjs [9:16|16:9]   Needs ffmpeg and python3 with numpy + scipy (or PYTHON=/path/to/python).
import fs from "node:fs"; import path from "node:path"; import { execFileSync } from "node:child_process"; import { fileURLToPath } from "node:url";
import { renderExplainer } from "../../core/render/render-video.mjs";
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, "../.."), out = path.join(here, "out"), aspect = process.argv[2] || "9:16", FPS = 30, PARTS = 4, dur = (14 * 4 * 60) / 132;
fs.mkdirSync(out, { recursive: true }); const target = path.relative(root, path.join(here, "index.html")), ff = (...a) => execFileSync("ffmpeg", ["-v", "error", "-y", ...a], { stdio: "inherit" }), raw = path.join(out, "raw.wav"), snd = path.join(out, "sound.wav");
execFileSync(process.env.PYTHON || "python3", [path.join(here, "music.py"), raw], { stdio: "inherit" }); ff("-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", snd);
const frames = Math.floor(dur * FPS), n = Math.ceil(frames / PARTS), parts = [...Array(PARTS).keys()].map((i) => path.join(out, `part${i}.mp4`));
await Promise.all(parts.map((outMp4, i) => renderExplainer({ target, aspect, fps: FPS, startTime: (i * n) / FPS, duration: Math.min(n, frames - i * n) / FPS, outMp4 })));
const list = path.join(out, "parts.txt"), film = path.join(out, `push-the-planet-${aspect.replace(":", "x")}.mp4`); fs.writeFileSync(list, parts.map((p) => `file '${p}'`).join("\n"));
ff("-f", "concat", "-safe", "0", "-i", list, "-i", snd, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", String(frames / FPS), "-movflags", "+faststart", film);
[...parts, list, raw, snd].forEach((f) => fs.rmSync(f)); console.log("built", film);
