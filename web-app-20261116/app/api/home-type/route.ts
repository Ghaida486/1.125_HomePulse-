import {env} from 'cloudflare:workers';
import {createPhotoHandler} from '../../../lib/home-type-recognition.mjs';

// Server-only Worker binding. No NEXT_PUBLIC_/VITE_ secret is defined.
const recognize = createPhotoHandler();
const handle = (request: Request) => recognize(request, env);
export const POST=handle;
export const GET=handle;
export const OPTIONS=handle;
