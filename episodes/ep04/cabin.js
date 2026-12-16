import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {rng} from './storm.js';
// Cabin interior in metres. Aisle along x, floor y=0, cabin centre y=1.2, radius 1.95
export function buildCabin(){
  const g=new THREE.Group();const R=1.95,CY=1.15,L=16;const parts={};
  // wall texture: u around (angle), v along length
  const c=document.createElement('canvas');c.width=2048;c.height=512;const x=c.getContext('2d');
  x.fillStyle='#d9dde3';x.fillRect(0,0,2048,512);
  for(let i=0;i<40;i++){x.strokeStyle='rgba(120,128,140,0.35)';x.lineWidth=2;x.beginPath();x.moveTo(i*51.2,0);x.lineTo(i*51.2,512);x.stroke();}
  const map=new THREE.CanvasTexture(c);map.colorSpace=THREE.SRGBColorSpace;map.wrapS=map.wrapT=THREE.RepeatWrapping;map.repeat.set(4,1);
  const shellG=new THREE.CylinderGeometry(R,R,L,96,1,true);shellG.rotateZ(Math.PI/2);
  const shellM=new THREE.MeshStandardMaterial({map,roughness:0.75,side:THREE.BackSide});const shell=new THREE.Mesh(shellG,shellM);shell.position.y=CY;g.add(shell);parts.shellM=shellM;
  // windows: textured quads on both walls
  const wc=document.createElement('canvas');wc.width=256;wc.height=384;const w=wc.getContext('2d');
  w.fillStyle='#c9ced6';w.beginPath();w.ellipse(128,192,118,180,0,0,7);w.fill();w.fillStyle='#aeb4be';w.beginPath();w.ellipse(128,192,96,156,0,0,7);w.fill();
  w.globalCompositeOperation='destination-out';w.beginPath();w.ellipse(128,192,74,126,0,0,7);w.fill();
  const wt=new THREE.CanvasTexture(wc);wt.colorSpace=THREE.SRGBColorSpace;
  const glc=document.createElement('canvas');glc.width=256;glc.height=384;const gg=glc.getContext('2d');const gr=gg.createRadialGradient(128,150,10,128,192,140);gr.addColorStop(0,'#fff');gr.addColorStop(1,'#7f93c8');gg.fillStyle=gr;gg.beginPath();gg.ellipse(128,192,76,128,0,0,7);gg.fill();
  const gt=new THREE.CanvasTexture(glc);gt.colorSpace=THREE.SRGBColorSpace;
  const bezM=new THREE.MeshStandardMaterial({map:wt,transparent:true,roughness:0.6});
  const glassM=new THREE.MeshBasicMaterial({map:gt,color:new THREE.Color(0.03,0.04,0.07),transparent:true});parts.winGlass=glassM;
  for(let k=0;k<17;k++){const X=6.25-k*0.82;for(const s of [1,-1]){const a=0.12;const y=CY+R*Math.sin(a)*1,z=s*R*Math.cos(a)*0.985;
      const q=new THREE.Mesh(new THREE.PlaneGeometry(0.26,0.39),bezM);q.position.set(X,y,z);q.rotation.y=s>0?Math.PI:0;q.rotation.x=0;g.add(q);
      const gl=new THREE.Mesh(new THREE.PlaneGeometry(0.26,0.39),glassM);gl.position.set(X,y,z+s*0.01);gl.rotation.y=s>0?Math.PI:0;g.add(gl);}}
  // front bulkhead with curtain
  {const bh=new THREE.Mesh(new THREE.CircleGeometry(R,64),new THREE.MeshStandardMaterial({color:0xcfd4dc,roughness:0.7}));bh.rotation.y=-Math.PI/2;bh.position.set(L/2-0.4,CY,0);g.add(bh);
   const cur=new THREE.Mesh(new THREE.PlaneGeometry(1.0,2.1),new THREE.MeshStandardMaterial({color:0x1f2f5a,roughness:0.9}));cur.rotation.y=-Math.PI/2;cur.position.set(L/2-0.45,1.05,0);g.add(cur);
   const sign=new THREE.Mesh(new THREE.PlaneGeometry(0.5,0.12),new THREE.MeshBasicMaterial({color:new THREE.Color(0.4,2.0,0.8)}));sign.rotation.y=-Math.PI/2;sign.position.set(L/2-0.46,2.3,0);g.add(sign);}
  // floor
  const fl=new THREE.Mesh(new THREE.PlaneGeometry(L,3.6),new THREE.MeshStandardMaterial({color:0x2b3552,roughness:0.95}));fl.rotation.x=-Math.PI/2;fl.position.y=0.02;g.add(fl);
  // aisle lights strip
  for(const z of [0.33,-0.33]){const s=new THREE.Mesh(new THREE.BoxGeometry(L,0.01,0.02),new THREE.MeshBasicMaterial({color:new THREE.Color(0.4,0.8,2.0)}));s.position.set(0,0.03,z);g.add(s);}
  // overhead bins
  const binM=new THREE.MeshStandardMaterial({color:0xe9ecf0,roughness:0.45});
  for(const s of [1,-1]){const b=new THREE.Mesh(new RoundedBoxGeometry(L,0.42,0.62,3,0.08),binM);b.position.set(0,2.15,s*1.32);b.rotation.x=-s*0.32;g.add(b);
    const lip=new THREE.Mesh(new THREE.BoxGeometry(L,0.03,0.04),new THREE.MeshBasicMaterial({color:new THREE.Color(0.5,0.9,2.2)}));lip.position.set(0,1.92,s*1.0);g.add(lip);}
  // ceiling light
  const ceil=new THREE.Mesh(new THREE.BoxGeometry(L,0.02,0.5),new THREE.MeshBasicMaterial({color:new THREE.Color(0.25,0.35,0.8)}));ceil.position.set(0,2.75,0);g.add(ceil);
  // seats
  const seatM=new THREE.MeshStandardMaterial({color:0x22335e,roughness:0.85});const headrestM=new THREE.MeshStandardMaterial({color:0xd8dde6,roughness:0.8});
  const cushion=new RoundedBoxGeometry(0.46,0.14,0.48,3,0.05),back=new RoundedBoxGeometry(0.46,0.72,0.12,3,0.05),cover=new RoundedBoxGeometry(0.4,0.16,0.125,3,0.04);
  const seatPos=[];for(let r=0;r<17;r++){const X=6.6-r*0.82;for(const s of [1,-1])for(let k=0;k<3;k++)seatPos.push([X,s*(0.55+k*0.48)]);}
  parts.seatX=seatPos;
  const iC=new THREE.InstancedMesh(cushion,seatM,seatPos.length),iB=new THREE.InstancedMesh(back,seatM,seatPos.length),iH=new THREE.InstancedMesh(cover,headrestM,seatPos.length);const m=new THREE.Matrix4(),q=new THREE.Quaternion(),one=new THREE.Vector3(1,1,1);
  seatPos.forEach(([X,Z],i)=>{m.compose(new THREE.Vector3(X,0.45,Z),q.identity(),one);iC.setMatrixAt(i,m);
    q.setFromAxisAngle(new THREE.Vector3(0,0,1),-0.14);m.compose(new THREE.Vector3(X-0.24,0.85,Z),q,one);iB.setMatrixAt(i,m);m.compose(new THREE.Vector3(X-0.29,1.18,Z),q,one);iH.setMatrixAt(i,m);});
  // seats face +x? passengers face forward = +x. back is behind (−x side)
  g.add(iC,iB,iH);
  // passengers (heads + shoulders) in most seats
  const R1=rng(77);const heads=[],bods=[];seatPos.forEach(([X,Z],i)=>{const rr_=R1();if(Math.abs(X-1.68)<0.1&&Z>0)return;if(rr_<0.78){heads.push([X-0.12,1.12+R1()*0.06,Z+(R1()-0.5)*0.05,R1()]);bods.push([X-0.1,0.82,Z]);}});
  const skin=[0xf1c7a8,0xd9a27e,0xa86e4a,0x7a4a2e,0xe8b896];const hairs=[0x1b1410,0x3b2a1c,0x6b4a2a,0xb08850,0x222222];
  const hG=new THREE.SphereGeometry(0.105,20,14),hairG=new THREE.SphereGeometry(0.112,20,14,0,Math.PI*2,0,Math.PI*0.55),bG=new THREE.CapsuleGeometry(0.17,0.32,6,14);
  const iHd=new THREE.InstancedMesh(hG,new THREE.MeshStandardMaterial({roughness:0.6}),heads.length),iHr=new THREE.InstancedMesh(hairG,new THREE.MeshStandardMaterial({roughness:0.8}),heads.length),iBd=new THREE.InstancedMesh(bG,new THREE.MeshStandardMaterial({roughness:0.9}),bods.length);
  const col=new THREE.Color();const cl=[0x5b6b8a,0x8a3b3b,0x3b6b4a,0x2b2b2b,0x7a6a5a,0x456080];
  heads.forEach(([X,Y,Z,r],i)=>{m.compose(new THREE.Vector3(X,Y,Z),q.setFromEuler(new THREE.Euler(r*0.3-0.15,0,-0.25+r*0.2)),new THREE.Vector3(1,1.12,0.92));iHd.setMatrixAt(i,m);iHr.setMatrixAt(i,m);
    iHd.setColorAt(i,col.set(skin[Math.floor(r*5)]));iHr.setColorAt(i,col.set(hairs[Math.floor(r*977)%5]));});
  bods.forEach(([X,Y,Z],i)=>{m.compose(new THREE.Vector3(X,Y,Z),q.setFromAxisAngle(new THREE.Vector3(0,0,1),-0.15),new THREE.Vector3(1,1,1.25));iBd.setMatrixAt(i,m);iBd.setColorAt(i,col.set(cl[i%6]));});
  g.add(iHd,iHr,iBd);
  // lights
  const amb=new THREE.AmbientLight(0x6a78b0,0.35);g.add(amb);parts.amb=amb;
  const fill=new THREE.PointLight(0x8fa0ff,3,12,1.5);fill.position.set(0,2.6,0);g.add(fill);
  const flash=new THREE.DirectionalLight(0xc8d4ff,0);flash.position.set(0,1.5,5);g.add(flash);parts.flash=flash;
  const flash2=new THREE.DirectionalLight(0xc8d4ff,0);flash2.position.set(0,1.5,-5);g.add(flash2);parts.flash2=flash2;
  g.userData.parts=parts;return g;
}

// close-up tray table with coffee cup: built in front of camera space (metres)
export function buildTray(){
  const g=new THREE.Group();const p={};
  const back=new THREE.Mesh(new RoundedBoxGeometry(0.5,0.9,0.12,4,0.05),new THREE.MeshStandardMaterial({color:0x22335e,roughness:0.85}));back.position.set(0,0.45,0);g.add(back);
  const tray=new THREE.Mesh(new RoundedBoxGeometry(0.44,0.025,0.3,3,0.01),new THREE.MeshStandardMaterial({color:0x9aa1ab,roughness:0.5}));tray.position.set(0,0.3,0.2);g.add(tray);p.tray=tray;
  // cup
  const prof=[];for(let i=0;i<=20;i++){const t=i/20;prof.push(new THREE.Vector2(0.032+0.012*t,t*0.1));}prof.push(new THREE.Vector2(0.046,0.102));
  const cupM=new THREE.MeshPhysicalMaterial({color:0xf6f3ee,roughness:0.5,side:THREE.DoubleSide});const cup=new THREE.Mesh(new THREE.LatheGeometry(prof,40),cupM);
  const bottom=new THREE.Mesh(new THREE.CircleGeometry(0.032,30),cupM);bottom.rotation.x=-Math.PI/2;bottom.position.y=0.002;
  const sleeve=new THREE.Mesh(new THREE.CylinderGeometry(0.0445,0.039,0.04,40,1,true),new THREE.MeshStandardMaterial({color:0x8a5a35,roughness:0.9,side:THREE.DoubleSide}));sleeve.position.y=0.055;
  const coffee=new THREE.Mesh(new THREE.CircleGeometry(0.041,40),new THREE.MeshPhysicalMaterial({color:0x3a1f0f,roughness:0.12,clearcoat:1}));coffee.rotation.x=-Math.PI/2;coffee.position.y=0.085;
  const cupG=new THREE.Group();cupG.add(cup,bottom,sleeve,coffee);cupG.position.set(0.05,0.3125,0.22);g.add(cupG);p.cupG=cupG;p.coffee=coffee;
  // spill puddle + droplets
  const pud=new THREE.Mesh(new THREE.CircleGeometry(1,40),new THREE.MeshPhysicalMaterial({color:0x3a1f0f,roughness:0.1,clearcoat:1,transparent:true}));pud.rotation.x=-Math.PI/2;pud.position.set(0.12,0.3135,0.24);pud.scale.set(0.001,0.001,1);g.add(pud);p.pud=pud;
  p.drops=[];for(let i=0;i<9;i++){const d=new THREE.Mesh(new THREE.SphereGeometry(0.003+0.002*(i%3),10,8),new THREE.MeshPhysicalMaterial({color:0x4a2a14,roughness:0.1,clearcoat:1}));d.visible=false;g.add(d);p.drops.push(d);}
  g.userData.parts=p;return g;
}
