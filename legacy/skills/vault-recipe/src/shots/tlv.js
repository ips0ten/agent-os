// Timeline of the VAULT film. The voice is ONE uncut take (sound/voice.mp3); it starts T0 seconds into the film.
// V = where each word STARTS in the take (seconds), read off the take's 20 ms level curve (Whisper only for the order).
// "They locked the skill in a vault. Three numbers. Watch the dial... There... There... Got it. I'm in. No Blender. Just Claude Code.
//  Comment the three numbers. I'll send you the skill."
// Where a word starts on a weak consonant the time is the consonant's (Claude 9.04 / vowel 9.14, Code 9.38 / 9.46, skill 0.50 / 0.62: the first "skill" is timed on its vowel, the picture's beat).
// This take whispers "Watch the dial... There..." (about 14 dB under the rest): the mix lifts that phrase, the picture does not care.
export const T0 = 0.10;
export const V = {
  they: 0.06, locked: 0.30, the: 0.44, skill: 0.62, in: 0.87, a: 1.16, vault: 1.44,
  three: 2.22, numbers: 2.42,
  watch: 3.22, the2: 3.54, dial: 3.70,
  there1: 4.66, there2: 5.56, got: 6.33, it: 6.52,
  im: 6.99, in2: 7.12,
  no: 7.80, blender: 8.04,
  just: 8.74, claude: 9.08, code: 9.42,
  comment: 10.08, the3: 10.42, three2: 10.56, numbers2: 10.72,
  ill: 11.38, send: 11.50, you: 11.68, the4: 11.80, skill2: 11.92, end: 12.23,
};
export const F = (k) => T0 + V[k];      // film time of a word
export const END = 13.5;                // film length: the voice ends at 12.33, the end card holds for a little over a second
