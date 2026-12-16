const {chromium}=require('/opt/npm-tools/node_modules/playwright');const {spawn}=require('child_process');const fs=require('fs');
(async()=>{const [out,t0s,t1s]=process.argv.slice(2);const T0=+t0s,T1=+t1s,FPS=30;
const ff=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-r','30',out+'.tmp.mp4'],{stdio:['pipe','inherit','inherit']});
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('E:',e.message));
await p.goto('http://localhost:8765/short.html');await p.waitForFunction('window.ready',{timeout:120000});
const n0=Math.round(T0*FPS),n1=Math.round(T1*FPS);const st=Date.now();
for(let f=n0;f<n1;f++){const d=await p.evaluate(t=>frame(t),f/FPS);const buf=Buffer.from(d.split(',')[1],'base64');if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
 if(f%60==0)console.log(`frame ${f}/${n1} ${((Date.now()-st)/(f-n0+1)).toFixed(0)}ms/f`);}
ff.stdin.end();await new Promise(r=>ff.on('close',r));fs.renameSync(out+'.tmp.mp4',out);await b.close();console.log('done',out);})();
