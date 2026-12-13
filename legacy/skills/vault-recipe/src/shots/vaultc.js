// debug view: inside the lock, everything landed, no lens blur
import { make } from './vault.js';
export const build = (K) => make(K, { id: 'vaultc', allOn: 1, open: 0, dialAt: 5, lens: 0, poses: [[-1, 0, [0, 0.50, -0.55], -22, 36, 0.52, 5, 'snap', 0]] });
