/* A worker's code, run in the page itself: for a frame that allows no worker. Same messages, same order; each is copied, as it would be on its way to a worker.
   Use: const wk = inPage(sourceText) instead of new Worker(...). The source is one bundled script that sets onmessage and calls postMessage. Keep each of its slices under 8 ms. */
export function inPage(code) {
  const wk = { onmessage: null, postMessage: m => { const q = structuredClone(m); setTimeout(() => hear({ data: q }), 0); } }; let hear = () => { throw new Error('the worker code did not start'); };
  globalThis.__inPage = { say: m => { const q = structuredClone(m); setTimeout(() => wk.onmessage && wk.onmessage({ data: q }), 0); }, ready: f => { hear = f; } };
  const el = document.createElement('script'); el.textContent = `(() => { const { say: postMessage, ready } = globalThis.__inPage; let onmessage; ${code}\n; ready(e => onmessage(e)); })()`; document.head.append(el); el.remove(); delete globalThis.__inPage;
  return wk;
}
