// usage: node still.js out_dir t1 t2 ...
const {chromium}=require('/opt/npm-tools/node_modules/playwright');const fs=require('fs');
(async()=>{const [dir,...ts]=process.argv.slice(2);fs.mkdirSync(dir,{recursive:true});
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('E:',e.message));p.on('console',m=>{if(m.type()=='error'&&!/ReadPixels/.test(m.text()))console.log('C:',m.text())});
await p.goto('http://localhost:8766/'+(process.env.PAGE||'short.html')+'');await p.waitForFunction('window.ready',{timeout:120000});
for(const t of ts){const d=await p.evaluate(t=>frame(+t),t);fs.writeFileSync(`${dir}/t${(+t).toFixed(2)}.jpg`,Buffer.from(d.split(',')[1],'base64'));}
await b.close()})();
