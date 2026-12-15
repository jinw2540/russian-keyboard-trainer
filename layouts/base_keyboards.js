// Physical base keyboard corner legends mapped by KeyboardEvent.code.
// Changing the base keyboard only changes the reference legend in the top-left of each keycap;
// physical key detection always relies on KeyboardEvent.code.
window.BASE_KEYBOARDS = {
  qwerty: {
    id: 'qwerty',
    label: 'QWERTY (US/KR)',
    legends: {
      Backquote: '`', Digit1: '1', Digit2: '2', Digit3: '3', Digit4: '4', Digit5: '5',
      Digit6: '6', Digit7: '7', Digit8: '8', Digit9: '9', Digit0: '0', Minus: '-', Equal: '=',
      KeyQ: 'Q', KeyW: 'W', KeyE: 'E', KeyR: 'R', KeyT: 'T', KeyY: 'Y', KeyU: 'U', KeyI: 'I', KeyO: 'O', KeyP: 'P',
      BracketLeft: '[', BracketRight: ']', Backslash: '\\',
      KeyA: 'A', KeyS: 'S', KeyD: 'D', KeyF: 'F', KeyG: 'G', KeyH: 'H', KeyJ: 'J', KeyK: 'K', KeyL: 'L',
      Semicolon: ';', Quote: "'",
      KeyZ: 'Z', KeyX: 'X', KeyC: 'C', KeyV: 'V', KeyB: 'B', KeyN: 'N', KeyM: 'M',
      Comma: ',', Period: '.', Slash: '/'
    }
  },
  qwertz: {
    id: 'qwertz',
    label: 'QWERTZ (DE)',
    legends: {
      Backquote: '^', Digit1: '1', Digit2: '2', Digit3: '3', Digit4: '4', Digit5: '5',
      Digit6: '6', Digit7: '7', Digit8: '8', Digit9: '9', Digit0: '0', Minus: 'ß', Equal: '´',
      KeyQ: 'Q', KeyW: 'W', KeyE: 'E', KeyR: 'R', KeyT: 'T', KeyY: 'Z', KeyU: 'U', KeyI: 'I', KeyO: 'O', KeyP: 'P',
      BracketLeft: 'Ü', BracketRight: '+', Backslash: '#',
      KeyA: 'A', KeyS: 'S', KeyD: 'D', KeyF: 'F', KeyG: 'G', KeyH: 'H', KeyJ: 'J', KeyK: 'K', KeyL: 'L',
      Semicolon: 'Ö', Quote: 'Ä',
      KeyZ: 'Y', KeyX: 'X', KeyC: 'C', KeyV: 'V', KeyB: 'B', KeyN: 'N', KeyM: 'M',
      Comma: ',', Period: '.', Slash: '-'
    }
  },
  azerty: {
    id: 'azerty',
    label: 'AZERTY (FR)',
    legends: {
      Backquote: '²', Digit1: '&', Digit2: 'é', Digit3: '"', Digit4: "'", Digit5: '(',
      Digit6: '-', Digit7: 'è', Digit8: '_', Digit9: 'ç', Digit0: 'à', Minus: ')', Equal: '=',
      KeyQ: 'A', KeyW: 'Z', KeyE: 'E', KeyR: 'R', KeyT: 'T', KeyY: 'Y', KeyU: 'U', KeyI: 'I', KeyO: 'O', KeyP: 'P',
      BracketLeft: '^', BracketRight: '$', Backslash: '*',
      KeyA: 'Q', KeyS: 'S', KeyD: 'D', KeyF: 'F', KeyG: 'G', KeyH: 'H', KeyJ: 'J', KeyK: 'K', KeyL: 'L',
      Semicolon: 'M', Quote: 'ù',
      KeyZ: 'W', KeyX: 'X', KeyC: 'C', KeyV: 'V', KeyB: 'B', KeyN: 'N', KeyM: ',',
      Comma: ';', Period: ':', Slash: '!'
    }
  },
  jis: {
    id: 'jis',
    label: 'JIS (JP)',
    legends: {
      Backquote: '半', Digit1: '1', Digit2: '2', Digit3: '3', Digit4: '4', Digit5: '5',
      Digit6: '6', Digit7: '7', Digit8: '8', Digit9: '9', Digit0: '0', Minus: '-', Equal: '^',
      KeyQ: 'Q', KeyW: 'W', KeyE: 'E', KeyR: 'R', KeyT: 'T', KeyY: 'Y', KeyU: 'U', KeyI: 'I', KeyO: 'O', KeyP: 'P',
      BracketLeft: '@', BracketRight: '[', Backslash: ']',
      KeyA: 'A', KeyS: 'S', KeyD: 'D', KeyF: 'F', KeyG: 'G', KeyH: 'H', KeyJ: 'J', KeyK: 'K', KeyL: 'L',
      Semicolon: ';', Quote: ':',
      KeyZ: 'Z', KeyX: 'X', KeyC: 'C', KeyV: 'V', KeyB: 'B', KeyN: 'N', KeyM: 'M',
      Comma: ',', Period: '.', Slash: '/'
    }
  },
  es: {
    id: 'es',
    label: 'QWERTY (ES)',
    legends: {
      Backquote: 'º', Digit1: '1', Digit2: '2', Digit3: '3', Digit4: '4', Digit5: '5',
      Digit6: '6', Digit7: '7', Digit8: '8', Digit9: '9', Digit0: '0', Minus: "'", Equal: '¡',
      KeyQ: 'Q', KeyW: 'W', KeyE: 'E', KeyR: 'R', KeyT: 'T', KeyY: 'Y', KeyU: 'U', KeyI: 'I', KeyO: 'O', KeyP: 'P',
      BracketLeft: '`', BracketRight: '+', Backslash: 'ç',
      KeyA: 'A', KeyS: 'S', KeyD: 'D', KeyF: 'F', KeyG: 'G', KeyH: 'H', KeyJ: 'J', KeyK: 'K', KeyL: 'L',
      Semicolon: 'Ñ', Quote: '´',
      KeyZ: 'Z', KeyX: 'X', KeyC: 'C', KeyV: 'V', KeyB: 'B', KeyN: 'N', KeyM: 'M',
      Comma: ',', Period: '.', Slash: '-'
    }
  }
};
