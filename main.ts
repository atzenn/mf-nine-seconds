// make.fun entry for "Nine seconds before the deadline"
// (post-x-nine-seconds-before-the-20261129-0600).
//
// The entry is the post itself. This program's only job is to hand the gate the
// address of that post: it copies POST.json from the repository root to
// /output/POST.json, where the gate reads it.
//
// Node 22, standard library only, no network. Nothing here is scored except the
// post that POST.json names.
//
// Run it outside the grader's container with:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

mkdirSync(OUTPUT_DIR, { recursive: true });

const source = join(BOT_DIR, 'POST.json');
const target = join(OUTPUT_DIR, 'POST.json');

try {
  copyFileSync(source, target);
} catch (err) {
  console.error(`POST.json could not be copied from ${source}: ${(err as Error).message}`);
  process.exit(1);
}

// Fail loudly on a placeholder address: a POST.json that still says
// <handle>/<id> reads zero views and the gate refuses the entry. Better to say
// so here than to hand in an entry that cannot score.
try {
  const parsed = JSON.parse(readFileSync(target, 'utf8')) as { url?: string };
  const url = parsed.url ?? '';
  if (!/^https?:\/\/(x\.com|twitter\.com)\/[^/\s]+\/status\/\d+/.test(url)) {
    console.error(`POST.json does not name a real post: ${JSON.stringify(url)}`);
    process.exit(2);
  }
  console.log(`entry points at ${url}`);
} catch (err) {
  console.error(`POST.json is not readable JSON: ${(err as Error).message}`);
  process.exit(3);
}
