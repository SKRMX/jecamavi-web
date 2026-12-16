import {bundle} from "@remotion/bundler";
import {renderMedia,selectComposition,renderStill} from "@remotion/renderer";
import {mkdir} from "node:fs/promises";
import {resolve} from "node:path";
const destination=resolve(process.argv[2]||"out");
await mkdir(destination,{recursive:true});
const serveUrl=await bundle({entryPoint:resolve("index.tsx")});
for(const id of ["folio","nerve","roadflow","rewindrive","apordia","pulso"]){
 const composition=await selectComposition({serveUrl,id});
 await renderMedia({serveUrl,composition,codec:"h264",outputLocation:resolve(destination,id+".mp4"),concurrency:2,crf:23,muted:true});
 await renderStill({serveUrl,composition,frame:30,output:resolve(destination,id+".png")});
 console.log("Rendered",id);
}
