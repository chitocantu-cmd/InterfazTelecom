export const FPS = 30, W = 1080, H = 1920, DUR = 22;
export type V3 = [number, number, number];
export const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const tr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
export const sv = (x: number) => x * x * (3 - 2 * x);
export const sale = (x: number, n = 3) => 1 - Math.pow(1 - cl(x), n);
export const entra = (x: number, n = 3) => Math.pow(cl(x), n);
export const mz = (a: number, b: number, u: number) => a + (b - a) * u;
export const mz3 = (a: V3, b: V3, u: number): V3 => [mz(a[0], b[0], u), mz(a[1], b[1], u), mz(a[2], b[2], u)];
export const az = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
/** golpe que cae desde `a` con constante `k` */
export const golpe = (t: number, a: number, k = 6) => (t < a ? 0 : Math.exp(-(t - a) * k));
/** pulso de bombo: 120 BPM, un golpe cada 0.5 s en los tramos con ritmo */
export const ritmo = (t: number) => ((t >= 4 && t < 8) || (t >= 12 && t < 21)) ? Math.exp(-((t * 2) % 1) * 3.6) : 0;
export const AZUL: V3 = [.03, .22, 1], CIAN: V3 = [.08, .62, 1], PLATA: V3 = [.72, .84, 1], ORO: V3 = [1, .58, .13];
/** momentos clave, compartidos con audio/musica.py */
export const M = { tres: 8, dos: 9, uno: 10, negro: 11.5, boom: 12, galope: 16, caballo: 17, final: 21 };
