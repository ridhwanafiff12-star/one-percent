// S start, H home, T tree, W pond. par = tries allowed for three leaves.
export const LEVELS = [
  { map: ['..H..', '.....', 'WWWWW', '.....', '..S..'], bag: ['jump'], par: 2, say: 'Put the animal on a tile, then tap Go. Watch what it does.' },
  { map: ['....H', '...WT', '.....', '.T...', 'ST...'], bag: ['turn'], par: 2, say: 'A new animal. What is its power?' },
  { map: ['H....', '.T...', '.T...', '...T.', 'T...S'], light: true, bag: ['turn'], par: 2, say: 'The spirit is glowing now. Does that change anything?' },
  { map: ['....H', '.....', 'T...T', '.....', '...T.', 'S...T'], bag: ['jump', 'turn'], par: 2, say: 'Two animals. You have met them both.' },
  { map: ['..TTT', '.....', 'H....', '..W..', '.....', '....S'], bag: ['turn', 'light'], par: 3, say: 'Someone new. Look closely at the spirit.' },
  { map: ['.....', '...T.', '.W...', '.T...', '...W.', 'H...S'], bag: ['turn', 'light', 'turn'], par: 3, say: 'A long way home. The order matters.' },
  { map: ['....H', '....T', '.....', '....W', '.....', '..T.S'], bag: ['copy', 'jump'], par: 3, say: 'This last one is clever. Who did it meet before you?' },
  { map: ['.....', '..T.W', '.....', '...W.', '..W..', 'S...H'], light: true, bag: ['light', 'copy', 'turn'], par: 4, say: 'Think about who comes just before the clever one.' },
  { map: ['....W', '.....', '..W..', '.....', '....T', '.....', '.H..S'], bag: ['jump', 'copy', 'turn', 'light'], par: 4, say: 'All four together.' },
  { map: ['.....', '...W.', 'W....', '.....', 'W...H', '...T.', 'S....'], light: true, bag: ['turn', 'jump', 'copy', 'light', 'turn'], par: 5, say: 'The deepest part of the forest.' },
];
