import {mkdir,writeFile} from 'node:fs/promises';
// Portable local configuration, containing no hosted project ID or credentials.
// Never replace an existing deployment configuration.
await mkdir(new URL('../.openai/',import.meta.url),{recursive:true});
try {await writeFile(new URL('../.openai/hosting.json',import.meta.url),JSON.stringify({d1:null,r2:null})+'\n',{flag:'wx'});console.log('Local hosting configuration created.');}
catch(e){if(e.code!=='EEXIST')throw e;console.log('Existing hosting configuration preserved.');}
