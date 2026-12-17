// usage: node pre_encode.mjs <raw file>  — one encode at a time per job (lockf in wait_download.sh)
import { preEncode } from '../lib/stages.mjs';
await preEncode(process.argv[2]).catch(e => { console.error('pre-encode failed (compress stage will redo it):', e.message); });
