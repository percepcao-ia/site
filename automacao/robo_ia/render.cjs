// node render.cjs <url> <pasta de saída> <quadros "a,b,c"> [arquivo mjpeg]
const { chromium } = require("playwright"), fs = require("fs");
(async () => {
  const [url, dir, lista, mj] = process.argv.slice(2), b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const p = await b.newPage(); p.on("pageerror", e => { console.error("ERRO", e.message); process.exit(1); }); p.on("console", m => m.type() === "error" && console.error(m.text()));
  await p.goto(url); await p.waitForFunction("window.pronto", null, { timeout: 90000 });
  const [a, z] = lista.includes("-") ? lista.split("-").map(Number) : [], qs = lista.includes("-") ? Array.from({ length: z - a }, (_, i) => a + i) : lista.split(",").map(Number), out = mj && fs.openSync(mj, "w");
  for (const n of qs) { const u = Buffer.from((await p.evaluate(n => window.quadro(n), n)).split(",")[1], "base64"); mj ? fs.writeSync(out, u) : fs.writeFileSync(`${dir}/quadro_${String(n).padStart(5, "0")}.jpg`, u); }
  await b.close();
})();
