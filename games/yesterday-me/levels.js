// need = fewest selves that can do it, time = steps in one day.
export const LEVELS = [
  { map: ['H.A...', '####.#', '####.a', '####.#', '####S#', '######'], need: 2, time: 11, say: 'Stand on the round plate, then sleep. Tomorrow, yesterday’s you will do it again.' },
  { map: ['a.#..H', '#..##A', '..S...', '.####.', '......', '#..#.#'], need: 2, time: 9, say: 'Only one of you has to get out.' },
  { map: ['.##a..', '#.##.#', '.....A', '..B##H', '##...#', 'S..#b.'], need: 3, time: 18, say: 'Two doors. How many of you will it take?' },
  { map: ['A...#.', 'H#..##', '#..#S.', '..##..', '..#a..', '..a...'], need: 3, time: 17, say: 'This door needs both round plates at once.' },
  { map: ['HA....', '#.....', '..#.#.', '.#c##S', '.##a##', '...c..'], need: 2, time: 20, say: 'Cracked floor breaks after someone steps off it.' },
  { map: ['#a##.#', '..#..#', 'c#..BH', '.##..#', '.A.c..', 'S###.b'], need: 3, time: 17, say: 'Who crosses first matters.' },
  { map: ['#b.A.a', '####.#', '####S#', '####.#', 'H.B..#', '######'], need: 2, time: 16, say: 'Two days are enough, if you walk at a closed door and trust tomorrow.' },
  { map: ['a...#H', '##B#.c', '.b.#.#', '#.##.#', '..c.A#', '#..S##'], need: 2, time: 19, say: 'Yesterday can’t see the future. But you can plan it.' },
  { map: ['..B.a.', 'b.#.a.', 'S.##.#', '..#.#.', '.##.##', 'A...H#'], need: 3, time: 15, say: 'Three days, one plan.' },
  { map: ['#.A.a#', '#b#.#.', '..#...', '..###.', '.B..#.', '#H#.S.'], need: 2, time: 26, say: 'The longest day.' },
];
export const SPARE = 2; // extra days allowed beyond "need"
