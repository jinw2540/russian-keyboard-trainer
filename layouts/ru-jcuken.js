// Target Keyboard Layout Pack: Standard Russian (ЙЦУКЕН)
window.TARGET_LAYOUTS = window.TARGET_LAYOUTS || {};
window.TARGET_LAYOUTS['ru-jcuken'] = {
  id: 'ru-jcuken',
  langCode: 'ru',
  ttsLang: 'ru-RU',
  dir: 'ltr',
  alphabetOrder: 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя'.split(''),
  hasDiacritics: true,
  fallbackWeakLetters: ['ё', 'ж', 'э', 'б', 'ю', 'х'],
  freeSamples: [
    'Привет! Как дела?',
    'Спасибо большое!',
    'Я учу русский язык.'
  ],
  rows: [
    [
      { code: 'Backquote', char: 'ё', shift: 'Ё', fz: 'lp', isLetter: true },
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
      { code: 'BracketRight', char: 'ъ', shift: 'Ъ', fz: 'rp', isLetter: true },
      { code: 'Backslash', char: '\\', shift: '/', fz: 'rp', w: 1.3, special: true }
    ],
    [
      { code: 'CapsLock', label: 'Caps', fz: 'lp', w: 1.7, special: true },
      { code: 'KeyA', char: 'ф', shift: 'Ф', fz: 'lp', isLetter: true },
      { code: 'KeyS', char: 'ы', shift: 'Ы', fz: 'lr', isLetter: true },
      { code: 'KeyD', char: 'в', shift: 'В', fz: 'lm', isLetter: true },
      { code: 'KeyF', char: 'а', shift: 'А', fz: 'li', bump: true, isLetter: true },
      { code: 'KeyG', char: 'п', shift: 'П', fz: 'li', isLetter: true },
      { code: 'KeyH', char: 'р', shift: 'Р', fz: 'ri', isLetter: true },
      { code: 'KeyJ', char: 'о', shift: 'О', fz: 'ri', bump: true, isLetter: true },
      { code: 'KeyK', char: 'л', shift: 'Л', fz: 'rm', isLetter: true },
      { code: 'KeyL', char: 'д', shift: 'Д', fz: 'rr', isLetter: true },
      { code: 'Semicolon', char: 'ж', shift: 'Ж', fz: 'rp', isLetter: true },
      { code: 'Quote', char: 'э', shift: 'Э', fz: 'rp', isLetter: true },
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
      newKeys: ['ф', 'ы', 'в', 'а', 'п', 'р', 'о', 'л', 'д', 'ж'],
      descKey: 'stage.ru.1.desc',
      warmups: [
        { word: 'фыва', stress: 'фыва', mean: { ko: '왼손 홈로우 리듬', en: 'Left home-row drill', ru: 'Левый базовый ряд' }, pron: { ko: '프-으-브-아', en: 'f-y-v-a', ru: '' } },
        { word: 'олдж', stress: 'олдж', mean: { ko: '오른손 홈로우 리듬', en: 'Right home-row drill', ru: 'Правый базовый ряд' }, pron: { ko: '오-르-드-즈', en: 'o-l-d-zh', ru: '' } },
        { word: 'аоао', stress: 'аоао', mean: { ko: '양 검지 돌기(F·J) 감각', en: 'Index anchor bumps (F·J)', ru: 'Указательные (А·О)' }, pron: { ko: '아-오-아-오', en: 'a-o-a-o', ru: '' } },
        { word: 'прап', stress: 'прап', mean: { ko: '검지 안쪽(G·H) 확장', en: 'Inner index reach (G·H)', ru: 'Центр ряда (П·Р)' }, pron: { ko: '쁘-라-쁘', en: 'p-r-a-p', ru: '' } },
        { word: 'фыва олдж', stress: 'фыва олдж', mean: { ko: '홈로우 전체 왕복', en: 'Full home-row sweep', ru: 'Полный базовый ряд' }, pron: { ko: '홈로우 전체', en: 'fyva oldzh', ru: '' } }
      ]
    },
    {
      id: 'stage2', num: 2,
      newKeys: ['у', 'к', 'е', 'н', 'г', 'з'],
      descKey: 'stage.ru.2.desc',
      warmups: [
        { word: 'укен', stress: 'укен', mean: { ko: '윗줄 중앙 리듬', en: 'Top-row center rhythm', ru: 'Верхний ряд (У·К·Е·Н)' }, pron: { ko: '우-끄-예-느', en: 'u-k-ye-n', ru: '' } },
        { word: 'кегз', stress: 'кегз', mean: { ko: '윗줄 손가락 뻗기', en: 'Top-row reach', ru: 'Верхний ряд (К·Е·Г·З)' }, pron: { ko: '끄-예-그-즈', en: 'k-ye-g-z', ru: '' } },
        { word: 'рукн', stress: 'рукн', mean: { ko: '홈로우↔윗줄 전환', en: 'Home to top transition', ru: 'Переход вверх' }, pron: { ko: '루-끄-느', en: 'r-u-k-n', ru: '' } }
      ]
    },
    {
      id: 'stage3', num: 3,
      newKeys: ['я', 'ч', 'с', 'м', 'и', 'т'],
      descKey: 'stage.ru.3.desc',
      warmups: [
        { word: 'ячсм', stress: 'ячсм', mean: { ko: '왼손 아랫줄 리듬', en: 'Left bottom-row drill', ru: 'Нижний ряд (Я·Ч·С·М)' }, pron: { ko: '야-치-스-므', en: 'ya-ch-s-m', ru: '' } },
        { word: 'мита', stress: 'мита', mean: { ko: '아랫줄 검지 감각', en: 'Bottom index anchors', ru: 'Нижний центр (М·И·Т)' }, pron: { ko: '미-따', en: 'm-i-t-a', ru: '' } },
        { word: 'ситя', stress: 'ситя', mean: { ko: '아랫줄 교차 리듬', en: 'Bottom-row cross', ru: 'Чередование вниз' }, pron: { ko: '시-땨', en: 's-i-t-ya', ru: '' } }
      ]
    },
    {
      id: 'stage4', num: 4,
      newKeys: ['й', 'ц', 'ш', 'щ', 'х', 'ъ'],
      descKey: 'stage.ru.4.desc',
      warmups: [
        { word: 'йцук', stress: 'йцук', mean: { ko: '왼손 윗줄 완성', en: 'Left top-row complete', ru: 'ЙЦУК' }, pron: { ko: '이-쯔-우-끄', en: 'y-ts-u-k', ru: '' } },
        { word: 'шщзхъ', stress: 'шщзхъ', mean: { ko: '오른손 윗줄 완성', en: 'Right top-row complete', ru: 'ШЩЗХЪ' }, pron: { ko: '쉬-샤-즈-흐', en: 'sh-shch-z-kh', ru: '' } },
        { word: 'хъхъ', stress: 'хъхъ', mean: { ko: '대괄호 자리([·]) 감각', en: 'Bracket keys ([·])', ru: 'Клавиши [ и ]' }, pron: { ko: '흐-경음', en: 'kh-hard', ru: '' } }
      ]
    },
    {
      id: 'stage5', num: 5,
      newKeys: ['ь', 'б', 'ю', 'э', 'ё'],
      descKey: 'stage.ru.5.desc',
      warmups: [
        { word: 'ьбюэ', stress: 'ьбюэ', mean: { ko: '오른손 아랫줄·끝', en: 'Right corner letters', ru: 'Правый край (Ь·Б·Ю·Э)' }, pron: { ko: '연음-브-유-에', en: "soft-b-yu-e", ru: '' } },
        { word: 'ёэбю', stress: 'ёэбю', mean: { ko: '헷갈리는 4키 집중', en: 'Tricky 4 corner keys', ru: 'Сложные клавиши' }, pron: { ko: '요-에-브-유', en: 'yo-e-b-yu', ru: '' } },
        { word: 'ёлка эхо', stress: 'ёлка э́хо', mean: { ko: '왼쪽 끝(`)↔오른쪽 끝(\')', en: 'Far left (`) to far right (\')', ru: 'Крайние клавиши' }, pron: { ko: '욜까 에하', en: 'YOL-ka E-kha', ru: '' } }
      ]
    },
    { id: 'stage6', num: 6, newKeys: ['.', ',', '?', '!'], descKey: 'stage.ru.6.desc', warmups: [], roundSize: 8 },
    { id: 'weak', num: 99, newKeys: [], descKey: 'stage.weak.desc', warmups: [] }
  ]
};
