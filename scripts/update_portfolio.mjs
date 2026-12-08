// Wandelt die Antwort von eToro «get-my-portfolio-summary» (als JSON-Datei gespeichert)
// in das Portfolio-Format um, verschlüsselt es und ergänzt neue Kürzel in extra_tickers.txt.
//
// Aufruf: node scripts/update_portfolio.mjs /tmp/etoro_summary.json
// Die eToro-Datei liegt ausserhalb des Repos und wird danach gelöscht.

import { readFileSync, writeFileSync, existsSync, rmSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { tmpdir } from "node:os";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const raw = JSON.parse(readFileSync(process.argv[2], "utf8"));

function etoroToYahoo(sym) {
  const s = String(sym).trim().toUpperCase();
  const special = { "ROP.ZU": "RO.SW", "ROG.ZU": "RO.SW" };
  if (special[s]) return special[s];
  if (s.endsWith(".ZU")) return s.slice(0, -3) + ".SW";
  if (s.endsWith(".NV")) return s.slice(0, -3) + ".AS";
  if (s.endsWith(".FI")) return s.slice(0, -3) + ".HE";
  return s;
}

const positions = (raw.holdings || []).map(h => ({
  etoroSymbol: h.market.symbol,
  symbol: etoroToYahoo(h.market.symbol),
  name: h.market.name,
  value: h.value,
  invested: h.invested,
  pnlPercent: h.pnlPercent,
  leverage: h.avgLeverage,
}));
const portfolio = {
  updated: raw.timestamp || new Date().toISOString(),
  currency: raw.accountCurrency || "USD",
  totalValue: raw.totals?.totalValue ?? null,
  cash: raw.totals?.availableCash ?? null,
  positions,
};

const tmp = join(tmpdir(), `portfolio-${process.pid}.json`);
writeFileSync(tmp, JSON.stringify(portfolio));
try {
  execFileSync("node", [join(root, "scripts", "encrypt_portfolio.mjs"), tmp], { stdio: "inherit" });
} finally {
  rmSync(tmp, { force: true });
}

// Neue Kürzel für den Screener vormerken (nur Kürzel, keine Beträge).
// Krypto und Indizes (ohne Kennzahlen) werden übersprungen.
const extraFile = join(root, "scripts", "extra_tickers.txt");
const extra = existsSync(extraFile) ? readFileSync(extraFile, "utf8").split(/\s+/).filter(Boolean) : [];
// Kürzel, die schon im Universum sind, nicht nochmals aufführen (sonst wäre die Liste = dein Portfolio)
const stocksFile = join(root, "data", "stocks.json");
const universe = existsSync(stocksFile) ? JSON.parse(readFileSync(stocksFile, "utf8")).stocks.map(s => s.symbol) : [];
const known = new Set([...extra, ...universe]);
const skip = /^(BTC|ETH|SOL|XRP|ADA|DOGE)$|[0-9]{2}$|^(SPX500|NSDQ100|DJ30|GER40|UK100|SWITZERLAND20)$/i;
const added = positions.map(p => p.symbol).filter(s => !skip.test(s) && !known.has(s));
if (added.length) {
  writeFileSync(extraFile, [...extra, ...added].sort().join("\n") + "\n");
  console.log("Neue Kürzel in extra_tickers.txt:", added.join(", "));
}
console.log(`${positions.length} Positionen verarbeitet.`);
