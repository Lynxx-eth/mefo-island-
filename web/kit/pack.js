// files arrive as text so the page can carry them; this turns them back into models
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
// where the d/ and t/ folders are; the kit's own folder unless told otherwise
export const BASE = { url: (() => { try { return new URL('./', import.meta.url).href; } catch { return './'; } })() };
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
export async function text(url, on) { for (let n = 0; ; n++) try { const r = await fetch(BASE.url + url); if (!r.ok) throw new Error(url + ' ' + r.status); const total = +r.headers.get('x-size') || 0, rd = r.body.getReader(), c = []; for (;;) { const { done, value } = await rd.read(); if (done) break; c.push(value); on?.(value.length); } return JSON.parse(await new Blob(c).text()); } catch (e) { if (n > 1) throw e; await new Promise(k => setTimeout(k, 700 * (n + 1))); } }
export const bytes = s => { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a; };
export async function model(url, on) { const g = await loader.parseAsync(bytes((await text(url, on)).glb).buffer, ''); g.scene.updateMatrixWorld(true); return g.scene; }
export async function rig(url, on) { const g = await loader.parseAsync(bytes((await text(url, on)).glb).buffer, ''); g.scene.updateMatrixWorld(true); return g; }
