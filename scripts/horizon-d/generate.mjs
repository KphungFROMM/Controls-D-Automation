import fs from "node:fs/promises";
import { readFileSync } from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import sharp from "sharp";

const require = createRequire(import.meta.url);
const fontkit = require("../../node_modules/next/dist/compiled/@next/font/dist/fontkit").default;
const fontBase = fontkit(readFileSync("C:/Windows/Fonts/bahnschrift.ttf"));
const root = path.resolve("concept-kit-horizon-d");

const C = {
  deepSea: "#081A2B",
  voyage: "#146C94",
  horizon: "#39B8C8",
  sun: "#D7A23A",
  steel: "#75838E",
  sail: "#F5F1E8",
  white: "#FFFFFF",
  black: "#111417",
};

for (const dir of ["logos/svg", "logos/png", "icons/svg", "icons/png", "presentation", "tokens"]) {
  await fs.mkdir(path.join(root, dir), { recursive: true });
}

function doc(w, h, body, bg = null, label = "Controls D. Automation") {
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-label="${label}">${bg ? `<rect width="100%" height="100%" fill="${bg}"/>` : ""}${body}</svg>`;
}

function textPath(text, x, baseline, height, color, tracking = 0, weight = 500, width = 96) {
  const font = fontBase.getVariation({ wght: weight, wdth: width });
  const run = font.layout(text);
  const scale = height / font.capHeight;
  const trackUnits = tracking / scale;
  let cursor = 0;
  const parts = [];
  run.glyphs.forEach((glyph, i) => {
    const pos = run.positions[i];
    parts.push(`<path d="${glyph.path.toSVG()}" transform="translate(${cursor + pos.xOffset} ${pos.yOffset})" fill="${color}"/>`);
    cursor += pos.xAdvance + trackUnits;
  });
  return { svg: `<g transform="translate(${x} ${baseline}) scale(${scale} ${-scale})">${parts.join("")}</g>`, width: cursor * scale };
}

function mark({ primary = C.deepSea, blue = C.voyage, cyan = C.horizon, gold = C.sun } = {}) {
  return `<g aria-label="Horizon D compass and route mark">
    <path d="M123 117 A56 56 0 1 1 121 39" fill="none" stroke="${primary}" stroke-width="11" stroke-linecap="round"/>
    <path d="M80 11 L89 29 L80 25 L71 29 Z" fill="${gold}"/>
    <path d="M53 45 H75 C94 45 104 56 104 74 C104 92 94 103 75 103 H53 V92 H59 V56 H53 Z M72 56 V92 H75 C87 92 93 86 93 74 C93 62 87 56 75 56 Z" fill="${primary}" fill-rule="evenodd"/>
    <circle cx="109" cy="96" r="4.5" fill="${gold}"/>
    <path d="M29 111 C42 99 55 99 68 111 C81 123 94 123 107 111 C120 99 133 99 146 111" fill="none" stroke="${cyan}" stroke-width="6" stroke-linecap="round"/>
    <path d="M43 125 C54 116 65 116 76 125 C87 134 98 134 109 125 C120 116 131 116 142 125" fill="none" stroke="${blue}" stroke-width="4" stroke-linecap="round"/>
  </g>`;
}

function horizontal({ primary = C.deepSea, blue = C.voyage, cyan = C.horizon, gold = C.sun, secondary = C.steel, bg = null, compact = false } = {}) {
  const main = textPath("CONTROLS D.", 250, 112, 56, primary, 1.5, 570, 98);
  const sub = textPath("AUTOMATION", 253, 160, 18, primary, 9, 420, 100);
  const tag = textPath("CONTROL TODAY. AUTOMATE TOMORROW.", 250, 208, 10, secondary, 2.1, 360, 95);
  return doc(1040, compact ? 195 : 235, `
    <g transform="translate(35 25) scale(1.25)">${mark({ primary, blue, cyan, gold })}</g>
    ${main.svg}${sub.svg}
    <path d="M250 174 H${250 + sub.width}" stroke="${cyan}" stroke-width="3"/>
    ${compact ? "" : tag.svg}
  `, bg, "Controls D. Automation Horizon D horizontal logo");
}

function stacked({ primary = C.deepSea, blue = C.voyage, cyan = C.horizon, gold = C.sun, secondary = C.steel, bg = null } = {}) {
  const main = textPath("CONTROLS D.", 0, 0, 48, primary, 1.3, 570, 98);
  const sub = textPath("AUTOMATION", 0, 0, 17, primary, 8, 420, 100);
  const mx = (760 - main.width) / 2;
  const sx = (760 - sub.width) / 2;
  return doc(760, 485, `
    <g transform="translate(260 12) scale(1.5)">${mark({ primary, blue, cyan, gold })}</g>
    <g transform="translate(${mx} 0)">${main.svg.replace("translate(0 0)", "translate(0 348)")}</g>
    <g transform="translate(${sx} 0)">${sub.svg.replace("translate(0 0)", "translate(0 396)")}</g>
    ${textPath("CONTROL TODAY. AUTOMATE TOMORROW.", 194, 448, 10, secondary, 2.1, 360, 95).svg}
  `, bg, "Controls D. Automation Horizon D stacked logo");
}

function icon({ primary = C.deepSea, blue = C.voyage, cyan = C.horizon, gold = C.sun, bg = null } = {}) {
  return doc(168, 168, `${bg ? `<rect x="4" y="4" width="160" height="160" rx="35" fill="${bg}"/>` : ""}<g transform="translate(4 4)">${mark({ primary, blue, cyan, gold })}</g>`, null, "Controls D. Automation Horizon D icon");
}

const reversed = { primary: C.white, blue: "#4C9CC3", cyan: "#61D1DC", gold: "#F2B94D", secondary: "#B8C3CA" };
const logos = {
  "horizon-d-horizontal.svg": horizontal(),
  "horizon-d-horizontal-compact.svg": horizontal({ compact: true }),
  "horizon-d-stacked.svg": stacked(),
  "horizon-d-reversed-horizontal.svg": horizontal(reversed),
  "horizon-d-reversed-stacked.svg": stacked(reversed),
  "horizon-d-black.svg": horizontal({ primary: C.black, blue: C.black, cyan: C.black, gold: C.black, secondary: C.black, compact: true }),
  "horizon-d-white.svg": horizontal({ primary: C.white, blue: C.white, cyan: C.white, gold: C.white, secondary: C.white, compact: true }),
};
for (const [name, svg] of Object.entries(logos)) await fs.writeFile(path.join(root, "logos/svg", name), svg);

const icons = {
  "horizon-d-mark.svg": icon(),
  "horizon-d-mark-reversed.svg": icon(reversed),
  "horizon-d-app-icon.svg": icon({ ...reversed, bg: C.deepSea }),
  "horizon-d-mark-black.svg": icon({ primary: C.black, blue: C.black, cyan: C.black, gold: C.black }),
  "horizon-d-mark-white.svg": icon({ primary: C.white, blue: C.white, cyan: C.white, gold: C.white }),
};
for (const [name, svg] of Object.entries(icons)) await fs.writeFile(path.join(root, "icons/svg", name), svg);

async function png(svg, filename, width, height = null, background = null) {
  let im = sharp(Buffer.from(svg), { density: 300 }).resize({ width, height, fit: "contain" });
  if (background) im = im.flatten({ background });
  await im.png({ compressionLevel: 9 }).toFile(filename);
}

await png(logos["horizon-d-horizontal.svg"], path.join(root, "logos/png/horizon-d-horizontal-1600.png"), 1600);
await png(logos["horizon-d-horizontal-compact.svg"], path.join(root, "logos/png/horizon-d-horizontal-compact-1600.png"), 1600);
await png(logos["horizon-d-stacked.svg"], path.join(root, "logos/png/horizon-d-stacked-1400.png"), 1400);
await png(logos["horizon-d-reversed-horizontal.svg"], path.join(root, "logos/png/horizon-d-reversed-on-deep-sea-1600.png"), 1600, null, C.deepSea);

for (const size of [32, 64, 128, 256, 512, 1024]) {
  await png(icons["horizon-d-mark.svg"], path.join(root, `icons/png/horizon-d-mark-${size}.png`), size, size);
  await png(icons["horizon-d-app-icon.svg"], path.join(root, `icons/png/horizon-d-app-icon-${size}.png`), size, size);
}

const boardTitle = textPath("CONCEPT 7 / HORIZON D.", 76, 88, 28, C.deepSea, 1.2, 620, 98);
const board = doc(1600, 1200, `
  <rect width="1600" height="1200" fill="${C.sail}"/>
  <rect width="1600" height="12" fill="${C.sun}"/>
  ${boardTitle.svg}
  ${textPath("PROFESSIONAL AUTOMATION WITH AN ADVENTURE SPIRIT", 78, 128, 11, C.steel, 2, 400, 96).svg}
  <rect x="76" y="166" width="1448" height="340" rx="24" fill="${C.white}"/>
  <g transform="translate(215 215) scale(1.12)">${horizontal().replace(/^<svg[^>]*>|<\/svg>$/g, "")}</g>
  <rect x="76" y="542" width="470" height="278" rx="22" fill="${C.deepSea}"/>
  <g transform="translate(166 555) scale(1.45)">${mark(reversed)}</g>
  ${textPath("APP / SOFTWARE / SIGNAGE", 138, 790, 11, C.white, 1.5, 500, 96).svg}
  <rect x="574" y="542" width="950" height="278" rx="22" fill="${C.white}"/>
  ${textPath("THE STORY", 616, 598, 14, C.voyage, 1.4, 620, 96).svg}
  ${textPath("FOLLOW THE HORIZON", 616, 660, 34, C.deepSea, 1, 590, 98).svg}
  ${textPath("The compass signals direction. The D. carries identity and purpose.", 616, 714, 13, C.steel, .4, 390, 96).svg}
  ${textPath("The rising route line adds motion, optimism, and controlled progress.", 616, 744, 13, C.steel, .4, 390, 96).svg}
  ${textPath("Original nautical symbolism - no borrowed character or franchise artwork.", 616, 780, 11, C.sun, .5, 470, 96).svg}
  <rect x="76" y="854" width="1448" height="270" rx="22" fill="${C.white}"/>
  ${textPath("SYMBOL BREAKDOWN", 112, 906, 14, C.deepSea, 1.4, 620, 96).svg}
  <g transform="translate(115 930) scale(.75)">${mark()}</g>
  ${textPath("COMPASS", 244, 988, 12, C.deepSea, 1, 560, 96).svg}
  ${textPath("Direction + voyage", 244, 1017, 10, C.steel, .4, 380, 96).svg}
  ${textPath("+", 473, 992, 26, C.sun, 0, 600, 96).svg}
  ${textPath("D.", 535, 992, 28, C.deepSea, .5, 650, 96).svg}
  ${textPath("Identity + will", 535, 1022, 10, C.steel, .4, 380, 96).svg}
  ${textPath("+", 710, 992, 26, C.sun, 0, 600, 96).svg}
  <path d="M770 977 C788 963 806 963 824 977 C842 991 860 991 878 977" fill="none" stroke="${C.horizon}" stroke-width="7" stroke-linecap="round"/>
  ${textPath("HORIZON ROUTE", 900, 988, 12, C.deepSea, 1, 560, 96).svg}
  ${textPath("Motion + automation", 900, 1017, 10, C.steel, .4, 380, 96).svg}
  ${[[C.deepSea,"DEEP SEA"],[C.voyage,"VOYAGE"],[C.horizon,"HORIZON"],[C.sun,"SUN GOLD"],[C.steel,"STEEL"]].map(([color,name],i)=>`<rect x="${112+i*190}" y="1060" width="148" height="30" rx="6" fill="${color}"/>${textPath(name,112+i*190,1111,9,C.steel,1,460,96).svg}`).join("")}
`, null, "Controls D. Automation Horizon D customer concept board");
await fs.writeFile(path.join(root, "presentation/horizon-d-customer-concept-board.svg"), board);
await png(board, path.join(root, "presentation/horizon-d-customer-concept-board.png"), 1600, 1200);

await fs.writeFile(path.join(root, "tokens/design-tokens.json"), JSON.stringify({ concept: "Horizon D.", positioning: "Professional automation with an adventure spirit", colors: C, typography: { display: "Bahnschrift SemiBold outlined in SVG masters", body: "Arial" }, originalArtwork: true }, null, 2) + "\n");
await fs.writeFile(path.join(root, "README.md"), `# Controls D. Automation - Horizon D. Concept\n\nAn original professional identity with anime-adventure energy expressed through nautical symbolism, motion, and the meaningful D. It does not reproduce the One Piece logo or character artwork.\n\n## Customer review\n\nStart with \`presentation/horizon-d-customer-concept-board.png\` and \`Controls-D-Horizon-D-Concept-Presentation.pdf\`.\n\n## Included working assets\n\n- Horizontal and stacked SVG masters\n- Compact, reversed, black, and white variants\n- Standalone mark and app icon\n- Transparent PNG exports up to 1600 px\n- Customer concept board\n- Reproducible source generator\n\nAll lettering in the SVG masters is outlined.\n`);

console.log("Generated Horizon D. concept assets.");
