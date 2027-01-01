// node build_quran.mjs <node_modules> <outdir> : compact mushaf data from @quran.ws/text (KFGQPC Hafs v3)
import {createRequire} from 'module';import {writeFileSync} from 'fs';import {pathToFileURL} from 'url';
const [,,nm,out]=process.argv;const {Mushaf,ayahMark}=await import(pathToFileURL(nm+'/@quran.ws/text/quran-text.js'));
const h=await Mushaf.hafs();const raw=createRequire(import.meta.url)(nm+'/@quran.ws/text/data/hafs.json');
const rows=[],im=[],sur=[];
for(let s=1;s<=114;s++){const S=h.surah(s),m=raw.surahs[s-1];let p0;
 for(let a=1;a<=m.ayah_count;a++){const A=h.ayah(s,a);const i=raw.ayah_starts[raw.surahs.slice(0,s-1).reduce((x,y)=>x+y.ayah_count,0)+a-1];const e=raw.ayah_starts[raw.surahs.slice(0,s-1).reduce((x,y)=>x+y.ayah_count,0)+a]??raw.words.length;
  const pg=h.pageAt(i).number;p0??=pg;rows.push([s,a,pg,h.juzAt(i).number,A.render({marks:true}),ayahMark(a)]);im.push(raw.rasm_imlai.slice(i,e).join(' '))}
 sur.push([m.name_ar.replace(/[\u064b-\u0652]/g,''),m.revelation==='makki'?'مكية':'مدنية',m.ayah_count,p0])}
writeFileSync(out+'/quran.json','[\n'+rows.map(r=>JSON.stringify(r)).join(',\n')+'\n]');writeFileSync(out+'/search.json','[\n'+im.map(r=>JSON.stringify(r)).join(',\n')+'\n]');
writeFileSync(out+'/../surahs.js','// name, revelation, ayahs, first mushaf page\nconst SURAHS='+JSON.stringify(sur).replaceAll('],[','],\n[')+';\n// surah number of the first ayah on each page\nconst PAGE_SURAH='+JSON.stringify([...Array(604)].map((_,i)=>rows.find(r=>r[2]===i+1)[0]))+';\n');
// independent check against the quranenc text shipped in quran-json: same consonantal skeleton, ayah by ayah
const q=createRequire(import.meta.url)(nm+'/quran-json/dist/quran.json');const sk=t=>t.replace(/[^\u0621-\u063a\u0641-\u064a\u0671]/g,'').replace(/[أإآٱء]/g,'ا').replace(/[ىئي]/g,'ي').replace(/ؤ/g,'و');
let bad=[],k=0;q.forEach(c=>c.verses.forEach(v=>{const r=rows[k++];if(r[0]!==c.id||r[1]!==v.id||sk(r[4])!==sk(v.text))bad.push([r[0]+':'+r[1],sk(r[4]).slice(0,60),sk(v.text).slice(0,60)])}));
console.log(rows.length,'ayahs; skeleton mismatches',bad.length,bad.slice(0,8));console.log(rows[7],rows[261][4].slice(0,60),im[261].slice(0,60),sur[1],sur[17]);
