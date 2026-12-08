// Verschlüsselt das Portfolio mit dem öffentlichen Schlüssel aus data/key.json.
// Entschlüsseln kann nur, wer das Passwort kennt (im Browser, index.html).
//
// Aufruf: node scripts/encrypt_portfolio.mjs portfolio.json
//   portfolio.json: {"updated": "...", "currency": "USD", "totalValue": 123, "cash": 4,
//                    "positions": [{"symbol":"NVDA","etoroSymbol":"NVDA","name":"...","value":72.8,
//                                   "invested":90,"pnlPercent":-19.1}, ...]}
// Schreibt data/portfolio.enc.json. Die Klartextdatei danach löschen, nie committen.

import { readFileSync, writeFileSync } from "node:fs";
import { webcrypto as crypto } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const src = process.argv[2];
if (!src) { console.error("Pfad zur Portfolio-Datei fehlt."); process.exit(1); }

const key = JSON.parse(readFileSync(join(root, "data", "key.json"), "utf8"));
const plain = new TextEncoder().encode(JSON.stringify(JSON.parse(readFileSync(src, "utf8"))));
const b64 = buf => Buffer.from(buf).toString("base64");

const pub = await crypto.subtle.importKey("jwk", key.publicKey, { name: "RSA-OAEP", hash: "SHA-256" }, false, ["encrypt"]);
const aesRaw = crypto.getRandomValues(new Uint8Array(32));
const aes = await crypto.subtle.importKey("raw", aesRaw, "AES-GCM", false, ["encrypt"]);
const iv = crypto.getRandomValues(new Uint8Array(12));
const ciphertext = await crypto.subtle.encrypt({ name: "AES-GCM", iv }, aes, plain);
const wrappedKey = await crypto.subtle.encrypt({ name: "RSA-OAEP" }, pub, aesRaw);

const out = { v: 1, encrypted: new Date().toISOString(), wrappedKey: b64(wrappedKey), iv: b64(iv), ciphertext: b64(ciphertext) };
writeFileSync(join(root, "data", "portfolio.enc.json"), JSON.stringify(out));
console.log("data/portfolio.enc.json geschrieben,", plain.length, "Bytes verschlüsselt.");
