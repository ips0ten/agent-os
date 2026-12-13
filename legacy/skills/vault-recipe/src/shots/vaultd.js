// debug view: the whole door from the front, closed, everything lit, the dial at rest on a neutral digit, no lens blur
import { make } from './vault.js';
export const build = (K) => make(K, { id: 'vaultd', allOn: 1, open: 0, dialAt: 5, lens: 0, poses: [[-1, 0, [0, 0, 0], 0, 0, 5.2, 0, 'snap', 0]] });
