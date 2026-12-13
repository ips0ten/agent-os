// debug view: the reading window, the dial at rest on a neutral digit, no lens blur
import { make } from './vault.js';
export const build = (K) => make(K, { id: 'vaultw', open: 0, dialAt: 5, lens: 0, poses: [[-1, 0, [0, 0.809, 0.06], -7, 2, 0.60, 0, 'snap', 0]] });
