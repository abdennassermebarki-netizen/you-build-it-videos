#!/usr/bin/env node
// Builds the finished film: node projects/boiled-eggs/build.mjs <soundtrack file> [9:16|16:9]
// The soundtrack is copied in untouched; it is not stored in this repository.
import fs from "node:fs"; import path from "node:path"; import { execFileSync } from "node:child_process"; import { fileURLToPath } from "node:url";
import { renderExplainer } from "../../core/render/render-video.mjs";
const here = path.dirname(fileURLToPath(import.meta.url)), out = path.join(here, "out"), snd = process.argv[2], aspect = process.argv[3] || "9:16", FPS = 30, PARTS = 4;
if (!snd) throw new Error("Pass the soundtrack file"); fs.mkdirSync(out, { recursive: true });
const frames = Math.floor(JSON.parse(fs.readFileSync(path.join(here, "timeline.json"))).duration * FPS), n = Math.ceil(frames / PARTS), parts = [...Array(PARTS).keys()].map((i) => path.join(out, `part${i}.mp4`));
await Promise.all(parts.map((outMp4, i) => renderExplainer({ target: "projects/boiled-eggs/index.html", aspect, fps: FPS, startTime: (i * n) / FPS, duration: Math.min(n, frames - i * n) / FPS, outMp4 })));
const list = path.join(out, "parts.txt"), film = path.join(out, `boiled-eggs-${aspect.replace(":", "x")}.mp4`); fs.writeFileSync(list, parts.map((p) => `file '${p}'`).join("\n"));
execFileSync("ffmpeg", ["-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", list, "-i", snd, "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", film], { stdio: "inherit" });
[...parts, list].forEach((f) => fs.rmSync(f)); console.log("built", film);
