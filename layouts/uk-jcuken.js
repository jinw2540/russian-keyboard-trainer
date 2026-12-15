// Target Keyboard Layout Pack: Standard Ukrainian (ЙЦУКЕН Enhanced)
window.TARGET_LAYOUTS = window.TARGET_LAYOUTS || {};
window.TARGET_LAYOUTS['uk-jcuken'] = {
  id: 'uk-jcuken',
  langCode: 'uk',
  ttsLang: 'uk-UA',
  dir: 'ltr',
  alphabetOrder: 'абвгґдеєжзиіїйклмнопрстуфхцчшщьюя'.split(''),
  hasDiacritics: true,
  fallbackWeakLetters: ['ґ', 'ї', 'є', 'і', 'ж', 'б'],
  freeSamples: [
    'Привіт! Як справи?',
    'Дякую дуже!',
    'Я вчу українську мову.'
  ],
  rows: [
    [
      { code: 'Backquote', char: "'", shift: '₴', fz: 'lp' },
      { code: 'Digit1', char: '1', shift: '!', fz: 'lp' },
      { code: 'Digit2', char: '2', shift: '"', fz: 'lr' },
      { code: 'Digit3', char: '3', shift: '№', fz: 'lm' },
      { code: 'Digit4', char: '4', shift: ';', fz: 'li' },
      { code: 'Digit5', char: '5', shift: '%', fz: 'li' },
      { code: 'Digit6', char: '6', shift: ':', fz: 'ri' },
      { code: 'Digit7', char: '7', shift: '?', fz: 'ri' },
      { code: 'Digit8', char: '8', shift: '*', fz: 'rm' },
      { code: 'Digit9', char: '9', shift: '(', fz: 'rr' },
      { code: 'Digit0', char: '0', shift: ')', fz: 'rp' },
      { code: 'Minus', char: '-', shift: '_', fz: 'rp' },
      { code: 'Equal', char: '=', shift: '+', fz: 'rp' },
      { code: 'Backspace', label: '⌫', fz: 'rp', w: 1.7, special: true }
    ],
    [
      { code: 'Tab', label: 'Tab 🔊', fz: 'lp', w: 1.4, special: true },
      { code: 'KeyQ', char: 'й', shift: 'Й', fz: 'lp', isLetter: true },
      { code: 'KeyW', char: 'ц', shift: 'Ц', fz: 'lr', isLetter: true },
      { code: 'KeyE', char: 'у', shift: 'У', fz: 'lm', isLetter: true },
      { code: 'KeyR', char: 'к', shift: 'К', fz: 'li', isLetter: true },
      { code: 'KeyT', char: 'е', shift: 'Е', fz: 'li', isLetter: true },
      { code: 'KeyY', char: 'н', shift: 'Н', fz: 'ri', isLetter: true },
      { code: 'KeyU', char: 'г', shift: 'Г', fz: 'ri', isLetter: true },
      { code: 'KeyI', char: 'ш', shift: 'Ш', fz: 'rm', isLetter: true },
      { code: 'KeyO', char: 'щ', shift: 'Щ', fz: 'rr', isLetter: true },
      { code: 'KeyP', char: 'з', shift: 'З', fz: 'rp', isLetter: true },
      { code: 'BracketLeft', char: 'х', shift: 'Х', fz: 'rp', isLetter: true },
      { code: 'BracketRight', char: 'ї', shift: 'Ї', fz: 'rp', isLetter: true },
      { code: 'Backslash', char: 'ґ', shift: 'Ґ', fz: 'rp', w: 1.3, isLetter: true }
    ],
    [
      { code: 'CapsLock', label: 'Caps', fz: 'lp', w: 1.7, special: true },
      { code: 'KeyA', char: 'ф', shift: 'Ф', fz: 'lp', isLetter: true },
      { code: 'KeyS', char: 'і', shift: 'І', fz: 'lr', isLetter: true },
      { code: 'KeyD', char: 'в', shift: 'В', fz: 'lm', isLetter: true },
      { code: 'KeyF', char: 'а', shift: 'А', fz: 'li', bump: true, isLetter: true },
      { code: 'KeyG', char: 'п', shift: 'П', fz: 'li', isLetter: true },
      { code: 'KeyH', char: 'р', shift: 'Р', fz: 'ri', isLetter: true },
      { code: 'KeyJ', char: 'о', shift: 'О', fz: 'ri', bump: true, isLetter: true },
      { code: 'KeyK', char: 'л', shift: 'Л', fz: 'rm', isLetter: true },
      { code: 'KeyL', char: 'д', shift: 'Д', fz: 'rr', isLetter: true },
      { code: 'Semicolon', char: 'ж', shift: 'Ж', fz: 'rp', isLetter: true },
      { code: 'Quote', char: 'є', shift: 'Є', fz: 'rp', isLetter: true },
      { code: 'Enter', label: 'Enter ↵', fz: 'rp', w: 2.0, special: true }
    ],
    [
      { code: 'ShiftLeft', label: 'Shift', fz: 'lp', w: 2.2, special: true },
      { code: 'KeyZ', char: 'я', shift: 'Я', fz: 'lp', isLetter: true },
      { code: 'KeyX', char: 'ч', shift: 'Ч', fz: 'lr', isLetter: true },
      { code: 'KeyC', char: 'с', shift: 'С', fz: 'lm', isLetter: true },
      { code: 'KeyV', char: 'м', shift: 'М', fz: 'li', isLetter: true },
      { code: 'KeyB', char: 'и', shift: 'И', fz: 'li', isLetter: true },
      { code: 'KeyN', char: 'т', shift: 'Т', fz: 'ri', isLetter: true },
      { code: 'KeyM', char: 'ь', shift: 'Ь', fz: 'ri', isLetter: true },
      { code: 'Comma', char: 'б', shift: 'Б', fz: 'rm', isLetter: true },
      { code: 'Period', char: 'ю', shift: 'Ю', fz: 'rr', isLetter: true },
      { code: 'Slash', char: '.', shift: ',', fz: 'rp' },
      { code: 'ShiftRight', label: 'Shift', fz: 'rp', w: 2.5, special: true }
    ],
    [
      { code: 'Space', label: 'Space', fz: 'th', w: 7.5, special: true }
    ]
  ],
  stages: [
    {
      id: 'stage1', num: 1,
      newKeys: ['ф', 'і', 'в', 'а', 'п', 'р', 'о', 'л', 'д', 'ж'],
      descKey: 'stage.uk.1.desc',
      warmups: [
        { word: 'фіва', stress: 'фіва', mean: { ko: '왼손 홈로우 (S=І)', en: 'Left home-row (S=І)', ru: 'Левый ряд (S=І)' }, pron: { ko: '프-이-브-아', en: 'f-i-v-a', ru: 'фива' } },
        { word: 'олдж', stress: 'олдж', mean: { ko: '오른손 홈로우', en: 'Right home-row', ru: 'Правый ряд' }, pron: { ko: '오-르-드-즈', en: 'o-l-d-zh', ru: 'олдж' } },
        { word: 'аоіа', stress: 'аоіа', mean: { ko: '모음 F(А)·J(О)·S(І)', en: 'Vowels F(А)·J(О)·S(І)', ru: 'Гласные А·О·І' }, pron: { ko: '아-오-이-아', en: 'a-o-i-a', ru: 'аоиа' } }
      ]
    },
    { id: 'stage2', num: 2, newKeys: ['у', 'к', 'е', 'н', 'г', 'з'], descKey: 'stage.uk.2.desc', warmups: [] },
    { id: 'stage3', num: 3, newKeys: ['я', 'ч', 'с', 'м', 'и', 'т'], descKey: 'stage.uk.3.desc', warmups: [] },
    { id: 'stage4', num: 4, newKeys: ['й', 'ц', 'ш', 'щ', 'х', 'ї'], descKey: 'stage.uk.4.desc', warmups: [] },
    { id: 'stage5', num: 5, newKeys: ['ь', 'б', 'ю', 'є', 'ґ', "'"], descKey: 'stage.uk.5.desc', warmups: [] },
    { id: 'stage6', num: 6, newKeys: ['.', ',', '?', '!'], descKey: 'stage.uk.6.desc', warmups: [], roundSize: 8 },
    { id: 'weak', num: 99, newKeys: [], descKey: 'stage.weak.desc', warmups: [] }
  ]
};
