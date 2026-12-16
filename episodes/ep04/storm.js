import * as THREE from 'three';
import {LineSegments2} from 'three/addons/lines/LineSegments2.js';
import {LineSegmentsGeometry} from 'three/addons/lines/LineSegmentsGeometry.js';
import {LineMaterial} from 'three/addons/lines/LineMaterial.js';

export function rng(seed){let s=seed>>>0||1;return()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296;};}

// ---------- cloud textures ----------
function noise2(seed){const R=rng(seed);const N=64;const g=new Float32Array(N*N);for(let i=0;i<N*N;i++)g[i]=R();
  const sm=t=>t*t*(3-2*t);return (x,y)=>{const xi=Math.floor(x),yi=Math.floor(y),xf=x-xi,yf=y-yi;const at=(a,b)=>g[((a%N+N)%N)+((b%N+N)%N)*N];
    const a=at(xi,yi),b=at(xi+1,yi),c=at(xi,yi+1),d=at(xi+1,yi+1);const u=sm(xf),v=sm(yf);return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v;};}
export function cloudTextures(n=6,size=256){
  const out=[];for(let k=0;k<n;k++){const c=document.createElement('canvas');c.width=c.height=size;const x=c.getContext('2d');const img=x.createImageData(size,size);const nz=noise2(100+k*7);const R=rng(50+k);
    const blobs=[];for(let b=0;b<7;b++)blobs.push([0.5+(R()-0.5)*0.45,0.5+(R()-0.5)*0.3,0.18+R()*0.16]);
    for(let j=0;j<size;j++)for(let i=0;i<size;i++){const u=i/size,v=j/size;let d=0;for(const [bx,by,br] of blobs){const q=Math.hypot(u-bx,(v-by)*1.15)/br;d=Math.max(d,1-q);}
      let f=0,amp=0.5,fr=4;for(let o=0;o<5;o++){f+=amp*nz(u*fr+k*3.1,v*fr+k*1.7);amp*=0.5;fr*=2;}
      let a=Math.max(0,d*1.4+(f-0.5)*1.1-0.15);a=Math.min(1,a);a=a*a*(3-2*a);
      // shading: lighter top, darker bottom
      const sh=0.75+0.35*(1-v)+0.25*(f-0.5);const p=(j*size+i)*4;img.data[p]=img.data[p+1]=img.data[p+2]=Math.max(0,Math.min(255,sh*200));img.data[p+3]=a*255;}
    x.putImageData(img,0,0);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;out.push(t);}return out;}

// cloud field: array of sprites, lit by flashes
export class CloudField{
  constructor(scene,texs,{count=120,box=[[-60,60],[-14,10],[-40,40]],size=[10,26],seed=1,base=[0.06,0.075,0.11],speed=0}={}){
    this.group=new THREE.Group();scene.add(this.group);this.items=[];const R=rng(seed);this.box=box;this.base=base;this.speed=speed;
    for(let i=0;i<count;i++){const m=new THREE.SpriteMaterial({map:texs[i%texs.length],transparent:true,depthWrite:false,color:new THREE.Color(...base),rotation:R()*6.28,fog:false});
      const s=new THREE.Sprite(m);const sz=size[0]+R()*(size[1]-size[0]);s.scale.set(sz,sz*0.72,1);
      s.position.set(box[0][0]+R()*(box[0][1]-box[0][0]),box[1][0]+R()*(box[1][1]-box[1][0]),box[2][0]+R()*(box[2][1]-box[2][0]));
      s.userData={x0:s.position.x,glow:R()};this.group.add(s);this.items.push(s);}
  }
  update(t,flashes,{tint=[1,1,1],ambient=1,scroll=0}={}){
    const span=this.box[0][1]-this.box[0][0];const p=new THREE.Vector3();
    for(const s of this.items){let x=s.userData.x0-scroll*this.speed;x=((x-this.box[0][0])%span+span)%span+this.box[0][0];s.position.x=x;
      let r=this.base[0]*ambient,g=this.base[1]*ambient,b=this.base[2]*ambient;
      s.getWorldPosition(p);
      for(const f of flashes){if(f.i<=0)continue;const d=p.distanceTo(f.pos);const k=f.i/(1+(d/f.r)**2);r+=k*f.c[0];g+=k*f.c[1];b+=k*f.c[2];}
      s.material.color.setRGB(r*tint[0],g*tint[1],b*tint[2]);}
  }
}

// rain streaks around a centre (in camera-ish space)
export class Rain{
  constructor(scene,{count=2500,box=30,seed=3}={}){const R=rng(seed);this.n=count;this.box=box;const pos=new Float32Array(count*6);this.seeds=[];
    for(let i=0;i<count;i++)this.seeds.push([R(),R(),R(),0.7+R()*0.6]);
    this.geo=new THREE.BufferGeometry();this.geo.setAttribute('position',new THREE.BufferAttribute(pos,3));
    this.mat=new THREE.LineBasicMaterial({color:0x8fa8c8,transparent:true,opacity:0.35,depthWrite:false,fog:false});this.lines=new THREE.LineSegments(this.geo,this.mat);this.lines.frustumCulled=false;scene.add(this.lines);}
  update(t,center,vel,{len=0.06,bright=0.35}={}){const a=this.geo.attributes.position.array;const B=this.box;
    for(let i=0;i<this.n;i++){const [sx,sy,sz,sp]=this.seeds[i];
      const x=((sx*B - vel.x*t*sp)%B+B)%B-B/2,y=((sy*B - vel.y*t*sp)%B+B)%B-B/2,z=((sz*B - vel.z*t*sp)%B+B)%B-B/2;
      a.set([center.x+x,center.y+y,center.z+z,center.x+x+vel.x*len*sp,center.y+y+vel.y*len*sp,center.z+z+vel.z*len*sp],i*6);}
    this.geo.attributes.position.needsUpdate=true;this.mat.opacity=bright;}
}

// lightning bolt: jagged polyline with branches. Growth parameter g in [0,1].
export function boltPath(a,b,seed,{rough=0.22,branches=6,levels=7}={}){
  const R=rng(seed);let pts=[a.clone(),b.clone()];let disp=a.distanceTo(b)*rough;
  for(let l=0;l<levels;l++){const np=[pts[0]];for(let i=0;i<pts.length-1;i++){const p=pts[i],q=pts[i+1];const m=p.clone().add(q).multiplyScalar(0.5);
      m.add(new THREE.Vector3((R()-0.5)*disp,(R()-0.5)*disp,(R()-0.5)*disp));np.push(m,q);}pts=np;disp*=0.55;}
  const br=[];for(let k=0;k<branches;k++){const i=Math.floor((0.1+R()*0.75)*(pts.length-1));const p=pts[i];const dir=pts[Math.min(pts.length-1,i+4)].clone().sub(p).normalize();
    dir.add(new THREE.Vector3((R()-0.5)*1.6,(R()-0.5)*1.2,(R()-0.5)*1.6)).normalize();const L=a.distanceTo(b)*(0.08+R()*0.22);
    const sub=boltPath(p,p.clone().add(dir.multiplyScalar(L)),seed*7+k+1,{rough:0.3,branches:0,levels:5});br.push({start:i/(pts.length-1),pts:sub.main});}
  return {main:pts,branches:br};
}
export class Bolt{
  // builds fat-line segments for a bolt; color HDR
  constructor(scene,path,{width=4,color=[2.2,2.0,3.6],branchWidth=2}={}){
    this.path=path;this.objs=[];
    const mk=(pts,w)=>{const g=new LineSegmentsGeometry();const arr=[];for(let i=0;i<pts.length-1;i++)arr.push(pts[i].x,pts[i].y,pts[i].z,pts[i+1].x,pts[i+1].y,pts[i+1].z);g.setPositions(arr);
      const m=new LineMaterial({color:new THREE.Color(...color),linewidth:w,transparent:true,depthWrite:false,worldUnits:false,toneMapped:true});m.resolution.set(1080,1920);
      const o=new LineSegments2(g,m);o.frustumCulled=false;o.userData.n=pts.length-1;scene.add(o);return o;};
    this.main=mk(path.main,width);this.objs.push(this.main);
    this.br=path.branches.map(b=>{const o=mk(b.pts,branchWidth);o.userData.start=b.start;this.objs.push(o);return o;});
    this.glowMain=mk(path.main,width*4.5);this.glowMain.material.opacity=0.25;this.glowMain.material.color.setRGB(0.6,0.55,1.4);this.objs.push(this.glowMain);
  }
  set(g,intensity=1,{fromEnd=false}={}){ // g: growth 0..1
    const n=this.main.userData.n;const cnt=Math.max(0,Math.min(n,Math.floor(g*n)));
    const setCnt=(o,c)=>{o.geometry.instanceCount=c;o.visible=c>0&&intensity>0.001;};
    setCnt(this.main,cnt);setCnt(this.glowMain,cnt);
    this.main.material.opacity=Math.min(1,intensity);this.glowMain.material.opacity=0.28*Math.min(1,intensity);
    this.main.material.color.setRGB(1.6*intensity+0.4,1.5*intensity+0.4,2.6*intensity+0.6);
    for(const o of this.br){const s=o.userData.start;const gg=(g-s)/(1-s+1e-6)*1.6;setCnt(o,Math.max(0,Math.min(o.userData.n,Math.floor(gg*o.userData.n))));o.material.opacity=Math.min(1,intensity)*0.85;o.material.color.setRGB(1.2*intensity+0.3,1.1*intensity+0.3,2.2*intensity+0.5);}
  }
  dispose(scene){for(const o of this.objs){scene.remove(o);o.geometry.dispose();o.material.dispose();}}
}
