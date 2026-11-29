import primary from '../public/assets/homepulse-data.json?raw';
import fallback from '../public/assets/homepulse-fallback.json?raw';
import spec from '../public/openapi.json';
import {createApiHandler} from './public-api.mjs';
export const handleApi=createApiHandler(primary,fallback,spec);
