#!/usr/bin/env node
/**
 * Automated integrity tests for i18n UI locales (9 languages), 5 base keyboards,
 * 3 target layouts, 27 compiled locale packs, word/sentence typability,
 * diacritic glyph alignment, Katakana pronunciations, and index.html syntax.
 */
import fs from 'node:fs';
import vm from 'node:vm';

let failures = 0;
function assert(cond, msg) {
  if (!cond) {
    console.error('FAIL:', msg);
    failures++;
  }
}

const ALL_LANGS = ['ko', 'en', 'ru', 'ja', 'zh-CN', 'zh-TW', 'es', 'fr', 'de'];
const TARGET_LANGS = ['ru', 'uk', 'el'];
const BASE_KBS = ['qwerty', 'qwertz', 'azerty', 'jis', 'es'];

const sandbox = { window: {} };
const filesToLoad = [
  ...ALL_LANGS.map(l => `locales/ui.${l}.js`),
  'layouts/base_keyboards.js',
  'layouts/ru-jcuken.js',
  'layouts/uk-jcuken.js',
  'layouts/el-greek.js',
];
for (const tl of TARGET_LANGS) {
  filesToLoad.push(`data/${tl}/words.js`);
  for (const ui of ALL_LANGS) {
    filesToLoad.push(`data/${tl}/loc.${ui}.js`);
  }
}

for (const file of filesToLoad) {
  assert(fs.existsSync(file), `Missing expected bundle file: ${file}`);
  if (fs.existsSync(file)) {
    vm.runInNewContext(fs.readFileSync(file, 'utf8'), sandbox, { filename: file });
  }
}

// 1. UI Locale key parity & placeholder parity
const uiLocales = sandbox.window.UI_LOCALES || {};
const koKeys = Object.keys(uiLocales.ko || {}).sort();
assert(koKeys.length > 0, 'ui.ko.js loaded with keys');

for (const lang of ALL_LANGS) {
  assert(Boolean(uiLocales[lang]), `[ui.${lang}] locale object exists`);
  if (!uiLocales[lang]) continue;
  const keys = Object.keys(uiLocales[lang]).sort();
  const missing = koKeys.filter(k => !keys.includes(k));
  const extra = keys.filter(k => !koKeys.includes(k));
  assert(missing.length === 0, `[ui.${lang}] missing keys: ${missing.join(', ')}`);
  assert(extra.length === 0, `[ui.${lang}] extra keys: ${extra.join(', ')}`);

  for (const k of koKeys) {
    const val = String(uiLocales[lang][k] ?? '');
    assert(val.trim().length > 0, `[ui.${lang}] empty value for "${k}"`);
    const koPh = [...uiLocales.ko[k].matchAll(/\{(\w+)\}/g)].map(m => m[1]).sort().join(',');
    const curPh = [...val.matchAll(/\{(\w+)\}/g)].map(m => m[1]).sort().join(',');
    assert(koPh === curPh, `[ui.${lang}] placeholder mismatch for "${k}": ko={${koPh}} vs ${lang}={${curPh}}`);
  }
}

// 2. Physical base keyboards completeness
const baseKbs = sandbox.window.BASE_KEYBOARDS || {};
const qwertyCodes = Object.keys((baseKbs.qwerty && baseKbs.qwerty.legends) || {}).sort();
for (const kbId of BASE_KBS) {
  assert(Boolean(baseKbs[kbId]), `BASE_KEYBOARDS.${kbId} exists`);
  if (!baseKbs[kbId]) continue;
  const codes = Object.keys(baseKbs[kbId].legends || {}).sort();
  assert(
    codes.length === qwertyCodes.length && codes.every((c, idx) => c === qwertyCodes[idx]),
    `BASE_KEYBOARDS.${kbId} has all ${qwertyCodes.length} key codes`
  );
}

// 3. Verify index.html JS syntax, UI selectors, & every data-i18n / literal t('...') key exists
const html = fs.readFileSync('index.html', 'utf8');
const scriptMatch = html.match(/<script>([\s\S]*?)<\/script>\s*<\/body>/);
assert(Boolean(scriptMatch), 'index.html inline script found');
new vm.Script(scriptMatch[1], { filename: 'index.html' });

for (const lang of ALL_LANGS) {
  assert(html.includes(`value="${lang}"`), `index.html #sel-ui-lang includes option "${lang}"`);
}
for (const kbId of BASE_KBS) {
  assert(html.includes(`value="${kbId}"`), `index.html #sel-base-kb includes option "${kbId}"`);
}
for (const m of html.matchAll(/data-i18n="([^"]+)"/g)) {
  assert(m[1] in uiLocales.ko, `data-i18n key missing from locales: ${m[1]}`);
}
for (const m of scriptMatch[1].matchAll(/\bt\(\s*'([a-zA-Z0-9._-]+)'/g)) {
  assert(m[1] in uiLocales.ko, `t('${m[1]}') missing from locales`);
}

// 4. Verify all target layouts, word typability, glyph alignment, and all 27 locale packs
const COMBINING_ACUTE = '\u0301';
const KATAKANA_RE = /[\u30A0-\u30FF]/;
const layouts = sandbox.window.TARGET_LAYOUTS;
for (const [layoutId, layout] of Object.entries(layouts)) {
  const charSet = new Set([' ']);
  for (const row of layout.rows) {
    for (const k of row) {
      if (!k.special && k.char) {
        charSet.add(k.char);
        if (k.shift) charSet.add(k.shift);
      }
    }
  }
  const lc = layout.langCode;
  const words = sandbox.window.TARGET_WORD_CORES[lc] || [];
  assert(words.length > 0, `[${layoutId}] has words`);

  for (const w of words) {
    for (const ch of w.word) {
      assert(charSet.has(ch), `[${layoutId}] untypable char ${JSON.stringify(ch)} in word ${JSON.stringify(w.word)}`);
    }
    const glyphs = [];
    for (const ch of (w.stress || w.word)) {
      if (ch === COMBINING_ACUTE && glyphs.length > 0) glyphs[glyphs.length - 1] += ch;
      else glyphs.push(ch);
    }
    assert(glyphs.length === w.word.length, `[${layoutId}] glyph length mismatch: ${w.word} vs ${w.stress}`);
  }

  for (const ui of ALL_LANGS) {
    const loc = sandbox.window.TARGET_LOCS[`${lc}:${ui}`];
    assert(Boolean(loc), `[${lc}:${ui}] locale pack exists`);
    if (!loc) continue;
    assert(loc.sentences.length > 0, `[${lc}:${ui}] has sentences`);
    for (const s of loc.sentences) {
      for (const ch of s.word) {
        assert(charSet.has(ch), `[${layoutId}] untypable char ${JSON.stringify(ch)} in sentence ${JSON.stringify(s.word)}`);
      }
      if (ui !== 'ru' || lc !== 'ru') {
        assert(Boolean(s.mean && s.mean.trim()), `[${lc}:${ui}] missing sentence meaning for ${JSON.stringify(s.word)}`);
      }
      if (ui === 'ja') {
        assert(KATAKANA_RE.test(s.pron || ''), `[${lc}:ja] sentence missing Katakana pron: ${JSON.stringify(s.word)} -> ${JSON.stringify(s.pron)}`);
      }
    }
    if (ui !== 'ru' || lc !== 'ru') {
      const emptyMeanings = words.filter(w => !loc.meanings[w.word.toLowerCase()]);
      assert(emptyMeanings.length === 0, `[${lc}:${ui}] missing meanings: ${emptyMeanings.length}`);
    }
    if (ui === 'ja') {
      const badProns = words.filter(w => !KATAKANA_RE.test(loc.prons[w.word.toLowerCase()] || ''));
      assert(badProns.length === 0, `[${lc}:ja] missing Katakana prons: ${badProns.length}`);
    }
  }
}

if (failures > 0) {
  console.error(`FAILED with ${failures} error(s).`);
  process.exit(1);
}
console.log(
  `ALL TESTS PASSED: ${ALL_LANGS.length} UI locales (${koKeys.length} keys each), ` +
  `${BASE_KBS.length} base keyboards, 3 layouts (ru/uk/el), ${TARGET_LANGS.length * ALL_LANGS.length} locale packs verified.`
);
