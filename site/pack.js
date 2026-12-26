// Lighter downloads on the live site. A deploy (tools/pack.mjs) writes a squeezed copy of every model beside it
// and a list of all files; the game then takes the squeezed models, and sw.js keeps files on the phone between
// visits. In the repository PACKED is false, so a local game and the tests work without that step.
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { PACKED } from './packed.js';

if (PACKED) {
  const plain = GLTFLoader.prototype.load;
  GLTFLoader.prototype.load = function (url, onLoad, onProgress, onError) {
    if (!/\.glb$/.test(url)) return plain.call(this, url, onLoad, onProgress, onError);
    this.manager.itemStart(url);
    const done = () => this.manager.itemEnd(url);
    const squeezed = async () => {
      const r = await fetch(url + '.gz');
      if (!r.ok) throw Error(r.status);
      let data = await r.arrayBuffer();
      const head = new Uint8Array(data, 0, 2);
      if (head[0] === 0x1f && head[1] === 0x8b)         // unless the server has already unpacked it
        data = await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
      return data;
    };
    squeezed().then(
      data => this.parse(data, url.slice(0, url.lastIndexOf('/') + 1), g => { onLoad(g); done(); }, e => { onError?.(e); done(); }),
      () => { done(); plain.call(this, url, onLoad, onProgress, onError); });    // no copy, or an old phone: the model as it is
  };
  navigator.serviceWorker?.register('./sw.js').catch(e => console.warn('Files are not kept on this device', e));
}
