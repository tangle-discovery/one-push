// Where long work is done: in a worker, or, in a post on Disco, whose frame allows none, in slices in the page itself (node page/app/build.mjs with POST=1 sets INPAGE).
import { inPage } from './inpage.js';
export const away = code => INPAGE ? inPage(code) : new Worker(URL.createObjectURL(new Blob([code], { type: 'text/javascript' })));
