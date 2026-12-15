#!/usr/bin/env node
/**
 * Automated integrity tests for i18n UI locales, target layouts, word/sentence
 * typability, diacritic glyph alignment, and index.html syntax.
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

const sandbox = { window: {} };
for (const file of [
  'locales/ui.ko.js',
  'locales/ui.en.js',
  'locales/ui.ru.js',
  'layouts/base_keyboards.js',
  'layouts/ru-jcuken.js',
  'layouts/uk-jcuken.js',
  'layouts/el-greek.js',
  'data/ru/words.js', 'data/ru/loc.ko.js', 'data/ru/loc.en.js', 'data/ru/loc.ru.js',
  'data/uk/words.js', 'data/uk/loc.ko.js', 'data/uk/loc.en.js', 'data/uk/loc.ru.js',
  'data/el/words.js', 'data/el/loc.ko.js', 'data/el/loc.en.js', 'data/el/loc.ru.js'
]) {
  vm.runInNewContext(fs.readFileSync(file, 'utf8'), sandbox, { filename: file });
}

// 1. UI Locale key parity & placeholder parity
const uiLocales = sandbox.window.UI_LOCALES;
const langs = ['ko', 'en', 'ru'];
const koKeys = Object.keys(uiLocales.ko).sort();

for (const lang of langs) {
  const keys = Object.keys(uiLocales[lang]).sort();
  const missing = koKeys.filter(k => !keys.includes(k));
  const extra = keys.filter(k => !koKeys.includes(k));
  assert(missing.length === 0, `[ui.${lang}] missing keys: ${missing.join(', ')}`);
  assert(extra.length === 0, `[ui.${lang}] extra keys: ${extra.join(', ')}`);

  for (const k of koKeys) {
    const koPh = [...uiLocales.ko[k].matchAll(/\{(\w+)\}/g)].map(m => m[1]).sort().join(',');
    const curPh = [...(uiLocales[lang][k] || '').matchAll(/\{(\w+)\}/g)].map(m => m[1]).sort().join(',');
    assert(koPh === curPh, `[ui.${lang}] placeholder mismatch for "${k}": ko={${koPh}} vs ${lang}={${curPh}}`);
  }
}

// 2. Verify index.html JS syntax & every data-i18n / literal t('...') key exists
const html = fs.readFileSync('index.html', 'utf8');
const scriptMatch = html.match(/<script>([\s\S]*?)<\/script>\s*<\/body>/);
assert(Boolean(scriptMatch), 'index.html inline script found');
new vm.Script(scriptMatch[1], { filename: 'index.html' });

for (const m of html.matchAll(/data-i18n="([^"]+)"/g)) {
  assert(m[1] in uiLocales.ko, `data-i18n key missing from locales: ${m[1]}`);
}
for (const m of scriptMatch[1].matchAll(/\bt\(\s*'([a-zA-Z0-9._-]+)'/g)) {
  assert(m[1] in uiLocales.ko, `t('${m[1]}') missing from locales`);
}

// 3. Verify all target layouts, word typability, and glyph alignment
const COMBINING_ACUTE = '\u0301';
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

  for (const ui of langs) {
    const loc = sandbox.window.TARGET_LOCS[`${lc}:${ui}`];
    assert(Boolean(loc), `[${lc}:${ui}] locale pack exists`);
    assert(loc.sentences.length > 0, `[${lc}:${ui}] has sentences`);
    for (const s of loc.sentences) {
      for (const ch of s.word) {
        assert(charSet.has(ch), `[${layoutId}] untypable char ${JSON.stringify(ch)} in sentence ${JSON.stringify(s.word)}`);
      }
    }
    if (ui !== 'ru' || lc !== 'ru') {
      const emptyMeanings = words.filter(w => !loc.meanings[w.word.toLowerCase()]);
      assert(emptyMeanings.length === 0, `[${lc}:${ui}] missing meanings: ${emptyMeanings.length}`);
    }
  }
}

if (failures > 0) {
  console.error(`FAILED with ${failures} error(s).`);
  process.exit(1);
}
console.log(`ALL TESTS PASSED: 3 UI locales (${koKeys.length} keys each), 3 layouts (ru/uk/el), 100% typability & parity verified.`);
