// 팬덤 원본 미디어(_research/media) → 웹용(media/) 변환
import sharp from 'sharp';
import fs from 'fs'; import path from 'path';
const SRC='_research/media', OUT='media';
fs.mkdirSync(OUT,{recursive:true});
const safe=n=>n.replace(/\.[^.]+$/,'').replace(/[^A-Za-z0-9_-]+/g,'_').replace(/^_+|_+$/g,'');
const map={};
for(const f of fs.readdirSync(SRC)){
  const p=path.join(SRC,f); const ext=path.extname(f).toLowerCase();
  const head=fs.readFileSync(p).subarray(0,12).toString('latin1');
  let out;
  if(head.startsWith('\x89PNG')||ext==='.png'||!ext){
    out=safe(f)+'.webp';
    await sharp(p).resize({width:1600,height:1600,fit:'inside',withoutEnlargement:true}).webp({quality:80}).toFile(path.join(OUT,out));
  } else { out=safe(f)+ext; fs.copyFileSync(p,path.join(OUT,out)); }
  map[f]=out;
}
fs.writeFileSync('media/_map.json',JSON.stringify(map,null,1));
console.log(Object.keys(map).length);
