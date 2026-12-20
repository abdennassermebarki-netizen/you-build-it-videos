import fs from "node:fs";
const d = new URL(".", import.meta.url).pathname;
fs.writeFileSync(d + "index.html", fs.readFileSync(d + "template.html", "utf8")
  .replace("/*TIMELINE*/", fs.readFileSync(d + "timeline.json", "utf8").trim())
  .replace("/*WORDS*/", fs.readFileSync(d + "words.json", "utf8").trim()));
