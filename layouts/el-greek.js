// Target Keyboard Layout Pack: Standard Modern Greek (Ελληνικά)
window.TARGET_LAYOUTS = window.TARGET_LAYOUTS || {};
window.TARGET_LAYOUTS['el-greek'] = {
  id: 'el-greek',
  langCode: 'el',
  ttsLang: 'el-GR',
  dir: 'ltr',
  alphabetOrder: 'αβγδεζηθικλμνξοπρσςτυφχψω'.split(''),
  hasDiacritics: true,
  fallbackWeakLetters: ['θ', 'ξ', 'ψ', 'ω', 'ς', 'χ'],
  freeSamples: [
    'Γεια σου! Τι κανεις;',
    'Ευχαριστω πολυ!',
    'Μαθαινω ελληνικα.'
  ],
  rows: [
    [
      { code: 'Backquote', char: '`', shift: '~', fz: 'lp' },
      { code: 'Digit1', char: '1', shift: '!', fz: 'lp' },
      { code: 'Digit2', char: '2', shift: '@', fz: 'lr' },
      { code: 'Digit3', char: '3', shift: '#', fz: 'lm' },
      { code: 'Digit4', char: '4', shift: '$', fz: 'li' },
      { code: 'Digit5', char: '5', shift: '%', fz: 'li' },
      { code: 'Digit6', char: '6', shift: '^', fz: 'ri' },
      { code: 'Digit7', char: '7', shift: '&', fz: 'ri' },
      { code: 'Digit8', char: '8', shift: '*', fz: 'rm' },
      { code: 'Digit9', char: '9', shift: '(', fz: 'rr' },
      { code: 'Digit0', char: '0', shift: ')', fz: 'rp' },
      { code: 'Minus', char: '-', shift: '_', fz: 'rp' },
      { code: 'Equal', char: '=', shift: '+', fz: 'rp' },
      { code: 'Backspace', label: '⌫', fz: 'rp', w: 1.7, special: true }
    ],
    [
      { code: 'Tab', label: 'Tab 🔊', fz: 'lp', w: 1.4, special: true },
      { code: 'KeyQ', char: ';', shift: ':', fz: 'lp' },
      { code: 'KeyW', char: 'ς', shift: 'Σ', fz: 'lr', isLetter: true },
      { code: 'KeyE', char: 'ε', shift: 'Ε', fz: 'lm', isLetter: true },
      { code: 'KeyR', char: 'ρ', shift: 'Ρ', fz: 'li', isLetter: true },
      { code: 'KeyT', char: 'τ', shift: 'Τ', fz: 'li', isLetter: true },
      { code: 'KeyY', char: 'υ', shift: 'Υ', fz: 'ri', isLetter: true },
      { code: 'KeyU', char: 'θ', shift: 'Θ', fz: 'ri', isLetter: true },
      { code: 'KeyI', char: 'ι', shift: 'Ι', fz: 'rm', isLetter: true },
      { code: 'KeyO', char: 'ο', shift: 'Ο', fz: 'rr', isLetter: true },
      { code: 'KeyP', char: 'π', shift: 'Π', fz: 'rp', isLetter: true },
      { code: 'BracketLeft', char: '[', shift: '{', fz: 'rp' },
      { code: 'BracketRight', char: ']', shift: '}', fz: 'rp' },
      { code: 'Backslash', char: '\\', shift: '|', fz: 'rp', w: 1.3, special: true }
    ],
    [
      { code: 'CapsLock', label: 'Caps', fz: 'lp', w: 1.7, special: true },
      { code: 'KeyA', char: 'α', shift: 'Α', fz: 'lp', isLetter: true },
      { code: 'KeyS', char: 'σ', shift: 'Σ', fz: 'lr', isLetter: true },
      { code: 'KeyD', char: 'δ', shift: 'Δ', fz: 'lm', isLetter: true },
      { code: 'KeyF', char: 'φ', shift: 'Φ', fz: 'li', bump: true, isLetter: true },
      { code: 'KeyG', char: 'γ', shift: 'Γ', fz: 'li', isLetter: true },
      { code: 'KeyH', char: 'η', shift: 'Η', fz: 'ri', isLetter: true },
      { code: 'KeyJ', char: 'ξ', shift: 'Ξ', fz: 'ri', bump: true, isLetter: true },
      { code: 'KeyK', char: 'κ', shift: 'Κ', fz: 'rm', isLetter: true },
      { code: 'KeyL', char: 'λ', shift: 'Λ', fz: 'rr', isLetter: true },
      { code: 'Semicolon', char: '΄', shift: '¨', fz: 'rp' },
      { code: 'Quote', char: "'", shift: '"', fz: 'rp' },
      { code: 'Enter', label: 'Enter ↵', fz: 'rp', w: 2.0, special: true }
    ],
    [
      { code: 'ShiftLeft', label: 'Shift', fz: 'lp', w: 2.2, special: true },
      { code: 'KeyZ', char: 'ζ', shift: 'Ζ', fz: 'lp', isLetter: true },
      { code: 'KeyX', char: 'χ', shift: 'Χ', fz: 'lr', isLetter: true },
      { code: 'KeyC', char: 'ψ', shift: 'Ψ', fz: 'lm', isLetter: true },
      { code: 'KeyV', char: 'ω', shift: 'Ω', fz: 'li', isLetter: true },
      { code: 'KeyB', char: 'β', shift: 'Β', fz: 'li', isLetter: true },
      { code: 'KeyN', char: 'ν', shift: 'Ν', fz: 'ri', isLetter: true },
      { code: 'KeyM', char: 'μ', shift: 'Μ', fz: 'ri', isLetter: true },
      { code: 'Comma', char: ',', shift: '<', fz: 'rm' },
      { code: 'Period', char: '.', shift: '>', fz: 'rr' },
      { code: 'Slash', char: '/', shift: '?', fz: 'rp' },
      { code: 'ShiftRight', label: 'Shift', fz: 'rp', w: 2.5, special: true }
    ],
    [
      { code: 'Space', label: 'Space', fz: 'th', w: 7.5, special: true }
    ]
  ],
  stages: [
    {
      id: 'stage1', num: 1,
      newKeys: ['α', 'σ', 'δ', 'φ', 'γ', 'η', 'ξ', 'κ', 'λ'],
      descKey: 'stage.el.1.desc',
      warmups: [
        { word: 'ασδφ', stress: 'ασδφ', mean: { ko: '왼손 홈로우 (A·S·D·F)', en: 'Left home-row (A·S·D·F)', ru: 'Левый ряд' }, pron: { ko: '아-스-드-프', en: 'a-s-dh-f', ru: 'асдф' } },
        { word: 'ηξκλ', stress: 'ηξκλ', mean: { ko: '오른손 홈로우 (H·J·K·L)', en: 'Right home-row (H·J·K·L)', ru: 'Правый ряд' }, pron: { ko: '이-크스-끄-르', en: 'i-ks-k-l', ru: 'икс-к-л' } },
        { word: 'καλα', stress: 'καλά', mean: { ko: '좋아 / 잘 (홈로우 단어)', en: 'well / good', ru: 'хорошо' }, pron: { ko: '깔라', en: 'ka-LA', ru: 'кала' } }
      ]
    },
    { id: 'stage2', num: 2, newKeys: ['ε', 'ρ', 'τ', 'ι', 'ο', 'π'], descKey: 'stage.el.2.desc', warmups: [] },
    { id: 'stage3', num: 3, newKeys: ['ν', 'μ', 'υ', 'ς'], descKey: 'stage.el.3.desc', warmups: [] },
    { id: 'stage4', num: 4, newKeys: ['θ', 'ω', 'β'], descKey: 'stage.el.4.desc', warmups: [] },
    { id: 'stage5', num: 5, newKeys: ['ζ', 'χ', 'ψ'], descKey: 'stage.el.5.desc', warmups: [] },
    { id: 'stage6', num: 6, newKeys: ['.', ',', ';', '!'], descKey: 'stage.el.6.desc', warmups: [], roundSize: 8 },
    { id: 'weak', num: 99, newKeys: [], descKey: 'stage.weak.desc', warmups: [] }
  ]
};
