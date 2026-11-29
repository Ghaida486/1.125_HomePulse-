import fs from 'node:fs';
import {validateSnapshot} from '../public/model.js';
validateSnapshot(JSON.parse(fs.readFileSync(process.argv[2],'utf8')));
console.log('Complete snapshot contract passed.');
