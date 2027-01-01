// Parallel render: node render.mjs <aspect> <mix.wav> <out.mp4> [workers]
import fs from "node:fs"; import path from "node:path"; import { execFileSync, spawn } from "node:child_process"; import { fileURLToPath } from "node:url";
const HERE=path.dirname(fileURLToPath(import.meta.url)), FPS=30, a=process.argv.slice(2);
if(a[0]==="--part"){ const { renderExplainer }=await import("../../core/render/render-video.mjs"); await renderExplainer({target:"projects/bab-el-mandeb-short/index.html",aspect:a[1],fps:FPS,startTime:+a[2],duration:+a[3],outMp4:a[4]}); process.exit(0); }
const [aspect,wav,out,n="4"]=a, dur=JSON.parse(fs.readFileSync(path.join(HERE,"timeline.json"))).duration, N=Math.round(dur*FPS), step=Math.ceil(N/+n), parts=[];
await Promise.all([...Array(+n).keys()].map(i=>new Promise((ok,no)=>{ const f0=i*step,f1=Math.min(N,f0+step),f=path.resolve(`${out}.part${i}.mp4`); parts[i]=f; spawn(process.execPath,[fileURLToPath(import.meta.url),"--part",aspect,f0/FPS,(f1-f0)/FPS,f],{stdio:["ignore","ignore","inherit"],cwd:path.join(HERE,"../..")}).on("exit",c=>c?no(new Error("part "+i)):ok()); })));
fs.writeFileSync(out+".txt",parts.map(p=>`file '${p}'`).join("\n"));
execFileSync("ffmpeg",["-v","error","-y","-f","concat","-safe","0","-i",out+".txt","-i",wav,"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart","-shortest",out]); for(const p of [...parts,out+".txt"]) fs.unlinkSync(p); console.log("done",out);
