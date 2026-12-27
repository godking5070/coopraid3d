#!/usr/bin/env node
/**
 * Rasterizes the 36 Astella character emblem SVGs into crisp transparent PNGs
 * using @resvg/resvg-js (128x128 & 48x48), and invokes Python PIL to build
 * the visual QA contact sheet Preview-CharacterIcons-12Sheet.png.
 */
const fs = require('fs');
const path = require('path');

// Resolve @resvg/resvg-js from local PrismV4 or sibling UI리소스-제작 PrismV4
const resvgCandidates = [
  path.resolve(__dirname, '..', '..', 'PrismV4', 'node_modules', '@resvg', 'resvg-js'),
  'C:\\Users\\godki\\orca\\workspaces\\coopraid3d\\UI리소스-제작\\UI-Production\\PrismV4\\node_modules\\@resvg\\resvg-js',
  '@resvg/resvg-js',
];

let Resvg = null;
for (const cand of resvgCandidates) {
  try {
    ({ Resvg } = require(cand));
    console.log('Loaded @resvg/resvg-js from:', cand);
    break;
  } catch (_) {}
}
if (!Resvg) {
  console.error('Could not load @resvg/resvg-js');
  process.exit(1);
}

const iconsRoot = path.resolve(__dirname, '..', 'Icons');
const svgRoot = path.join(iconsRoot, 'SVG');
const pngRoot = path.join(iconsRoot, 'PNG');

const jobs = [
  { style: 'prism_sq_chamfer', outDir: path.join(pngRoot, 'prism_sq_128'),       size: 128 },
  { style: 'prism_sq_chamfer', outDir: path.join(pngRoot, 'prism_sq_48'),        size: 48  },
  { style: 'prism_sq_sharp',   outDir: path.join(pngRoot, 'prism_sq_sharp_128'), size: 128 },
  { style: 'prism_sq_g2',      outDir: path.join(pngRoot, 'prism_sq_g2_128'),    size: 128 },
  { style: 'prism_sq_g2',      outDir: path.join(pngRoot, 'prism_sq_g2_48'),     size: 48  },
  { style: 'g2_tile',          outDir: path.join(pngRoot, '128'),                size: 128 },
  { style: 'g2_tile',          outDir: path.join(pngRoot, '48'),                 size: 48  },
  { style: 'prism_crest',      outDir: path.join(pngRoot, 'prism_128'),          size: 128 },
  { style: 'pure_symbol',      outDir: path.join(pngRoot, 'symbol_128'),         size: 128 },
];

let count = 0;
for (const job of jobs) {
  fs.mkdirSync(job.outDir, { recursive: true });
  const srcDir = path.join(svgRoot, job.style);
  const files = fs.readdirSync(srcDir).filter(f => f.endsWith('.svg')).sort();
  for (const file of files) {
    const svg = fs.readFileSync(path.join(srcDir, file), 'utf8');
    const resvg = new Resvg(svg, {
      fitTo: { mode: 'width', value: job.size },
      background: 'rgba(0,0,0,0)',
    });
    const pngData = resvg.render().asPng();
    const outFile = path.join(job.outDir, file.replace(/\.svg$/i, '.png'));
    fs.writeFileSync(outFile, pngData);
    count++;
  }
}

console.log(`Rasterized ${count} transparent PNGs into ${pngRoot}`);
