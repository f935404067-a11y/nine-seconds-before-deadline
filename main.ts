// Nine-seconds entry checker (Node 22, standard library only).
// The entry itself is one native video post on X from @fnwnbn179456, a
// 15-second countdown ending with make.fun's referral end card, with
// make.fun and the play code in the post text. This program checks the
// posted link in POST.json, checks the video file is present and is really
// an mp4, and copies POST.json to the output directory for the gate. It
// exits non-zero on any bad link or bad video file, so a broken entry
// fails loudly here instead of silently passing the gate.
//
// Outside the grader's container, MAKEFUN_BOT_DIR and MAKEFUN_OUTPUT_DIR
// stand in for /bot and /output:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const SRC = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const DEST = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const CLIP = 'nine-seconds-final.mp4';

const LINK = /^https:\/\/x\.com\/fnwnbn179456\/status\/[0-9]+$/;

function die(why: string): never {
  console.error(`check failed: ${why}`);
  process.exit(1);
}

const postPath = join(SRC, 'POST.json');
if (!existsSync(postPath)) die(`POST.json is not in ${SRC}`);
const parsed = JSON.parse(readFileSync(postPath, 'utf8')) as { url?: unknown };
if (typeof parsed.url !== 'string' || !LINK.test(parsed.url)) {
  die(`not a valid post link: ${String(parsed.url)}`);
}

const clipPath = join(SRC, CLIP);
if (!existsSync(clipPath)) die(`${CLIP} is not in ${SRC}`);
const clipBytes = readFileSync(clipPath);
const head = clipBytes.subarray(0, 12);
const looksMp4 = head.length >= 8 && head.subarray(4, 8).toString('ascii') === 'ftyp';
if (!looksMp4) die(`${CLIP} does not look like an mp4 file`);
const sizeKb = Math.round(statSync(clipPath).size / 1024);
if (sizeKb < 10) die(`${CLIP} is suspiciously small: ${sizeKb} KB`);
const probe = clipBytes.subarray(0, Math.min(clipBytes.length, 1024 * 1024)).toString('latin1');
const hasMovieBox = probe.includes('moov') && probe.includes('mdat');
if (!hasMovieBox) die(`${CLIP} has no movie/data boxes in its first megabyte`);

mkdirSync(DEST, { recursive: true });
copyFileSync(postPath, join(DEST, 'POST.json'));
console.log(`post: ${parsed.url}`);
console.log(`video: ${CLIP}, ${sizeKb} KB, mp4 header ok, movie/data boxes present`);
console.log('summary: 1 link valid, 1 video file valid');
console.log('ok: video post checked, POST.json copied to output');
