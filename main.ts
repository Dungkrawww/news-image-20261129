// news-image-20261129 — "The World in One Page", Sunday 29 November 2026.
//
// The finished picture lives next to this file as entry.png. It was drawn
// by tools/make_image.py (Pillow plus local Noto fonts, no network), and
// this program only copies that file into the output directory the
// grader hands it, so the judge sees exactly the bytes we rendered.
//
// Run it locally with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// What the page shows (Sunday 29 November 2026, masthead
// "THE WORLD IN ONE PAGE") — 25 stories in all: 1 lead + 6 grid +
// 18 briefs.
//   Lead: Spain votes in a snap general election; polls favour the
//   conservative People's Party, which would lead a right-wing
//   government for the first time in 50 years.
//   Grid: Myanmar airstrikes kill 60, 21 at a wedding in Moe Bye;
//   Russian drones kill 10 civilians in Ukraine; a M5.0 quake shakes
//   Los Angeles; the Asadabad school blast toll rises to 10 dead and
//   110 wounded; Hamas says Israel tried to kill al-Hayya in Gaza City;
//   Alcaraz sends Spain into the Davis Cup final.
//   More: Netanyahu's unity-government offer to Eisenkot, Costa Rica
//   barring UN rapporteur Albanese, the UK DWP cyberattack, the Yemen
//   ship hijack ending, Iran's drone claim over Hormuz, Argentina's
//   Sea Lion ruling, Saudi missile intercepts, Gukesh v Sindarov 2-2,
//   the Air Force Cloud One breach, New Zealand's deadlock, Macy's
//   100th parade, Ecuador's El Nino floods, Pant's sixes record,
//   Brazilians duped into fighting for Russia, France's far-right
//   vigilantes, Black Friday spending, the Syrian prison story, and
//   AI labs nearing a maths shift for encryption.

import { copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
copyFileSync(new URL("./entry.png", import.meta.url), join(outDir, "entry.png"));
