#!/usr/bin/env node
// Sharded render + soundtrack: node projects/dhikr-shorts/build.mjs <page> [9:16|16:9] [out.mp4], e.g. 01-palm
import fs from "node:fs"; import os from "node:os"; import path from "node:path";
import { execFileSync } from "node:child_process"; import { fileURLToPath } from "node:url";
import { renderExplainer } from "../../core/render/render-video.mjs";
const here = path.dirname(fileURLToPath(import.meta.url)), page = process.argv[2], aspect = process.argv[3] || "9:16";
const out = path.resolve(process.argv[4] || path.join(here, "../../videos", `short-${page}-${aspect.replace(":", "x")}.mp4`));
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "dhikr-")), DUR = { "01-palm": 36.5, "02-jar": 114.4, "03-rain": 75 }[page], SHARDS = 4, len = Math.ceil(DUR / SHARDS);
const parts = await Promise.all(Array.from({ length: SHARDS }, async (_, i) => {
  const outMp4 = path.join(tmp, `${i}.mp4`), startTime = i * len;
  await renderExplainer({ target: path.join(here, `${page}.html`), aspect, fps: 30, startTime, duration: Math.min(len, DUR - startTime), outMp4 });
  return outMp4;
}));
fs.writeFileSync(path.join(tmp, "list.txt"), parts.map(p => `file '${p}'`).join("\n"));
execFileSync("python3", [path.join(here, "sound.py"), page.slice(3), path.join(tmp, "a.wav")], { stdio: "inherit" });
execFileSync("ffmpeg", ["-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", path.join(tmp, "list.txt"), "-i", path.join(tmp, "a.wav"), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], { stdio: "inherit" });
fs.rmSync(tmp, { recursive: true, force: true }); console.log(out);
