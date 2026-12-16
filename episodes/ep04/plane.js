// Procedural airliner. Nose points +x, up +y, left wing +z.
import * as THREE from 'three';
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const lerp=(a,b,t)=>a+(b-a)*t;

export const FUS={L0:-7.2,L1:7.2,R:0.78};
// fuselage centreline + radius at x
export function fusAt(x){
  const R=FUS.R;let r=R,cy=0,sy=1;
  if(x>4.6){const s=clamp((x-4.6)/(FUS.L1-4.6));r=R*Math.pow(Math.max(0,1-s*s),0.5)*(1-0.06*s);cy=-0.2*s*s;}
  else if(x<-3.4){const s=clamp((-3.4-x)/(-3.4-FUS.L0));r=lerp(R,0.13,Math.pow(s,1.15));cy=0.55*Math.pow(s,1.4);}
  return {r,cy,sy};
}
export function fusPoint(x,th){ // th: 0 = +z (left side), PI/2 = top
  const f=fusAt(x);return new THREE.Vector3(x,f.cy+f.r*Math.sin(th)*1.04,f.r*Math.cos(th));
}

function rr(x,X,Y,w,h,r){x.beginPath();x.moveTo(X+r,Y);x.arcTo(X+w,Y,X+w,Y+h,r);x.arcTo(X+w,Y+h,X,Y+h,r);x.arcTo(X,Y+h,X,Y,r);x.arcTo(X,Y,X+w,Y,r);x.closePath();}

function liveryTex(style){
  // u: along x (0=tail,1=nose); v: around (0..1 = th 0..2PI, th measured from +z, going up)
  const W=4096,H=1024;const c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');
  const old=style==='old';
  const ux=X=>(X-FUS.L0)/(FUS.L1-FUS.L0)*W; const vy=th=>(1-((th/(2*Math.PI))%1+1)%1)*H; // canvas y grows downward
  // base
  x.fillStyle=old?'#c9ced3':'#f4f6f8';x.fillRect(0,0,W,H);
  if(old){for(let i=0;i<220;i++){x.fillStyle=`rgba(${120+Math.random()*80|0},${125+Math.random()*80|0},${130+Math.random()*80|0},0.10)`;x.fillRect(Math.random()*W,0,6+Math.random()*30,H);}}
  // belly (th from PI+0.5 .. 2PI-0.5)  => bottom
  const bTop=vy(Math.PI*2-0.55),bBot=vy(Math.PI+0.55);
  x.fillStyle=old?'#b6bcc2':'#c9d0d8';x.fillRect(0,Math.min(bTop,bBot),W,Math.abs(bBot-bTop));
  // each side: th≈0 (left, +z) and th≈PI (right)
  for(const side of [0,Math.PI]){
    const sgn=side===0?1:-1; // th grows upward on left side, downward on right side in v
    const yAt=d=>vy(side+sgn*d); // d: angle above horizontal on that side
    // cheatline
    const c1=old?'#c0392b':'#1f5fd6',c2=old?'#1d3557':'#3fe0ff';
    x.fillStyle=c1;x.fillRect(ux(-6.6),Math.min(yAt(-0.05),yAt(-0.2)),ux(7.0)-ux(-6.6),Math.abs(yAt(-0.05)-yAt(-0.2)));
    x.fillStyle=c2;x.fillRect(ux(-6.6),Math.min(yAt(-0.24),yAt(-0.3)),ux(7.0)-ux(-6.6),Math.abs(yAt(-0.24)-yAt(-0.3)));
    // windows
    const wy=yAt(0.12),wh=Math.abs(yAt(0.2)-yAt(0.04));
    for(let X=-3.3;X<4.1;X+=0.255){if(Math.abs(X-0.9)<0.2)continue;const px=ux(X);x.fillStyle='#15202e';rr(x,px-9,wy-wh/2,18,wh,8);x.fill();x.fillStyle='rgba(255,220,150,0.55)';rr(x,px-6,wy-wh/2+4,12,wh-8,6);x.fill();}
    // doors
    x.strokeStyle='rgba(60,70,80,0.65)';x.lineWidth=3;for(const X of [4.35,0.9,-3.55]){const px=ux(X);rr(x,px-22,yAt(0.42),44,Math.abs(yAt(-0.33)-yAt(0.42)),10);x.stroke();}
    // cockpit windows
    x.fillStyle='#0d141f';const cy0=yAt(0.42),cy1=yAt(0.2);
    x.beginPath();x.moveTo(ux(6.25),Math.min(cy0,cy1));x.lineTo(ux(6.62),Math.min(cy0,cy1)+ (sgn>0?0:0));x.lineTo(ux(6.78),Math.max(cy0,cy1));x.lineTo(ux(6.25),Math.max(cy0,cy1));x.closePath();x.fill();
    x.fillRect(ux(5.85),Math.min(cy0,cy1)+4,ux(6.18)-ux(5.85),Math.abs(cy1-cy0)-8);
  }
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;
}

function fuselageGeo(){
  const NX=180,NT=96,pos=[],uv=[],idx=[];
  for(let i=0;i<=NX;i++){const u=i/NX;const x=lerp(FUS.L0,FUS.L1,Math.pow(u,1.0));
    for(let j=0;j<=NT;j++){const th=j/NT*Math.PI*2;const p=fusPoint(x,th);pos.push(p.x,p.y,p.z);uv.push(u,j/NT);}}
  for(let i=0;i<NX;i++)for(let j=0;j<NT;j++){const a=i*(NT+1)+j,b=a+NT+1;idx.push(a,a+1,b,b,a+1,b+1);}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();return g;
}
// airfoil (upper/lower) y/c for chord position s 0..1
function airfoil(s,t=0.12,camber=0.02){const yt=5*t*(0.2969*Math.sqrt(s)-0.126*s-0.3516*s*s+0.2843*s*s*s-0.1036*s*s*s*s);const yc=camber*4*s*(1-s);return [yc+yt,yc-yt];}
// loft a surface between sections [{le:Vector3, chord, twistUp:Vector3(up dir), thick}]
function loft(sections,{vertical=false,ns=40}={}){
  const pos=[],idx=[],uv=[];const NS=ns;// chord samples, top+bottom loop
  sections.forEach((S,k)=>{for(let i=0;i<=2*NS;i++){let s,up;if(i<=NS){s=1-i/NS;up=true;}else{s=(i-NS)/NS;up=false;}s=0.5-0.5*Math.cos(s*Math.PI);
      const [yu,yl]=airfoil(s,S.thick,S.camber??0.02);const yy=(up?yu:yl)*S.chord;
      const p=S.le.clone().add(new THREE.Vector3(-s*S.chord,0,0));if(vertical)p.z+=yy;else p.y+=yy;pos.push(p.x,p.y,p.z);uv.push(i/(2*NS),k/(sections.length-1));}});
  const R=2*NS+1;for(let k=0;k<sections.length-1;k++)for(let i=0;i<2*NS;i++){const a=k*R+i,b=a+R;idx.push(a,b,a+1,b,b+1,a+1);}
  // tip cap
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();return g;
}
function mirrorZ(g){const m=g.clone();m.scale(1,1,-1);const ix=m.index.array;for(let i=0;i<ix.length;i+=3){const t=ix[i+1];ix[i+1]=ix[i+2];ix[i+2]=t;}m.computeVertexNormals();return m;}

export function buildPlane({style='new'}={}){
  const plane=new THREE.Group();const parts={};
  const paint=new THREE.MeshPhysicalMaterial({map:liveryTex(style),roughness:style==='old'?0.32:0.38,metalness:style==='old'?0.75:0.05,clearcoat:0.7,clearcoatRoughness:0.2});
  const wTex=(()=>{const c=document.createElement('canvas');c.width=1024;c.height=512;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,1024,512);
    // u: 0..0.5 upper (TE->LE), 0.5..1 lower (LE->TE); v: root->tip (canvas y top=tip)
    x.fillStyle='#b9c0c8';x.fillRect(480,0,64,512);
    x.strokeStyle='rgba(90,100,110,0.55)';x.lineWidth=2;for(const u of [0.06,0.14,0.3,0.7,0.86,0.94]){x.beginPath();x.moveTo(u*1024,0);x.lineTo(u*1024,512);x.stroke();}
    for(let k=1;k<9;k++){x.beginPath();x.moveTo(0,k*57);x.lineTo(1024,k*57);x.globalAlpha=0.5;x.stroke();x.globalAlpha=1;}
    x.fillStyle='rgba(70,80,90,0.25)';x.fillRect(0,40,0.14*1024,190);x.fillRect(0,260,0.14*1024,200);x.fillRect(0.86*1024,40,0.14*1024,190);x.fillRect(0.86*1024,260,0.14*1024,200);
    const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;})();
  const wingMat=new THREE.MeshPhysicalMaterial({map:wTex,color:style==='old'?0xbfc5cb:0xd9dde2,roughness:0.42,metalness:style==='old'?0.8:0.35,clearcoat:0.3});
  const darkMat=new THREE.MeshStandardMaterial({color:0x14181e,roughness:0.6,metalness:0.4});
  const nacMat=new THREE.MeshPhysicalMaterial({color:style==='old'?0xb8bec4:0xe8ebef,roughness:0.3,metalness:style==='old'?0.8:0.2,clearcoat:0.8});
  const fus=new THREE.Mesh(fuselageGeo(),paint);plane.add(fus);parts.fus=fus;
  // wings
  const wsec=[];const span=7.6,sweep=Math.tan(30*Math.PI/180),dih=Math.tan(6*Math.PI/180);
  const zr=0.55,root={x:1.35,y:-0.42};
  for(let k=0;k<=12;k++){const t=k/12;const z=zr+t*(span-zr);const kink=t<0.32;
    const chord=kink?lerp(4.6,2.6,t/0.32):lerp(2.6,0.85,(t-0.32)/0.68);
    const le=new THREE.Vector3(root.x-(z-zr)*sweep,root.y+(z-zr)*dih,z);
    // straight trailing edge inboard (kink)
    wsec.push({le,chord,thick:lerp(0.14,0.1,t),camber:0.025});}
  const wingL=loft(wsec);const wingR=mirrorZ(wingL);
  const fair=new THREE.Mesh(new THREE.SphereGeometry(1,48,24),new THREE.MeshPhysicalMaterial({color:style==='old'?0xaab0b6:0xc9d0d8,roughness:0.4,metalness:style==='old'?0.7:0.1,clearcoat:0.6}));fair.scale.set(3.4,0.5,0.86);fair.position.set(-0.1,-0.5,0);plane.add(fair);
  const wl=new THREE.Mesh(wingL,wingMat),wr=new THREE.Mesh(wingR,wingMat);plane.add(wl,wr);parts.wingL=wl;parts.wingR=wr;
  // winglets
  const tipLe=wsec[wsec.length-1].le;const wgs=[];for(let k=0;k<=6;k++){const t=k/6;wgs.push({le:new THREE.Vector3(tipLe.x-t*0.9-0.05,tipLe.y+t*1.1,tipLe.z+0.25*t*t),chord:lerp(0.85,0.35,t),thick:0.09,camber:0});}
  const wgL=loft(wgs,{vertical:true});plane.add(new THREE.Mesh(wgL,paint.clone()),new THREE.Mesh(mirrorZ(wgL),paint.clone()));
  // horizontal stabilizer
  const hs=[];const hsx=-5.7;const tcy=fusAt(hsx).cy;for(let k=0;k<=8;k++){const t=k/8;const z=0.15+t*3.0;hs.push({le:new THREE.Vector3(hsx-(z-0.15)*Math.tan(34*Math.PI/180),tcy-0.05+(z-0.15)*0.08,z),chord:lerp(1.9,0.65,t),thick:0.1,camber:0});}
  const hsL=loft(hs);plane.add(new THREE.Mesh(hsL,wingMat),new THREE.Mesh(mirrorZ(hsL),wingMat));
  // vertical fin
  const vf=[];for(let k=0;k<=10;k++){const t=k/10;const yy=t*2.9;vf.push({le:new THREE.Vector3(-4.3-yy*Math.tan(40*Math.PI/180)-(t<0.15?0:0),fusAt(-5.2).cy+0.35+yy,0),chord:lerp(2.9,1.0,t),thick:0.1,camber:0});}
  const vfG=loft(vf,{vertical:true});
  const finMat=new THREE.MeshPhysicalMaterial({color:style==='old'?0xc0392b:0x1f5fd6,roughness:0.35,metalness:style==='old'?0.5:0.1,clearcoat:0.8});
  const fin=new THREE.Mesh(vfG,finMat);plane.add(fin);parts.fin=fin;
  // fin logo (bolt) as decal plane both sides
  if(style!=='old'){const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');x.fillStyle='#ffd23f';x.beginPath();[[150,10],[70,140],[125,140],[95,246],[195,100],[135,100],[175,10]].forEach((p,i)=>i?x.lineTo(...p):x.moveTo(...p));x.closePath();x.fill();
    const tx=new THREE.CanvasTexture(c);tx.colorSpace=THREE.SRGBColorSpace;for(const s of [1,-1]){const d=new THREE.Mesh(new THREE.PlaneGeometry(1.25,1.25),new THREE.MeshPhysicalMaterial({map:tx,transparent:true,roughness:0.35,clearcoat:0.8,polygonOffset:true,polygonOffsetFactor:-2}));d.position.set(-5.85,fusAt(-5.2).cy+1.75,s*0.085);d.rotation.y=s>0?0:Math.PI;d.rotation.z=0;plane.add(d);}}
  // titles as decals
  if(style!=='old'){const c=document.createElement('canvas');c.width=1024;c.height=200;const x=c.getContext('2d');x.font='italic 900 150px "Fira Sans"';x.textAlign='center';x.textBaseline='middle';x.fillStyle='#1f5fd6';x.fillText('ELI AIR',512,104);
    const tx=new THREE.CanvasTexture(c);tx.colorSpace=THREE.SRGBColorSpace;tx.anisotropy=8;
    for(const s of [1,-1]){const th=0.5;const m=new THREE.Mesh(new THREE.PlaneGeometry(2.4,0.47,24,1),new THREE.MeshPhysicalMaterial({map:tx,transparent:true,roughness:0.38,clearcoat:0.7,polygonOffset:true,polygonOffsetFactor:-4,depthWrite:false}));
      // bend plane onto fuselage
      const p=m.geometry.attributes.position;for(let i=0;i<p.count;i++){const yy=p.getY(i);const a=th+yy/(FUS.R*1.02);p.setXYZ(i,p.getX(i),FUS.R*1.045*Math.sin(a)-0.0,FUS.R*1.012*Math.cos(a));}m.geometry.computeVertexNormals();
      m.position.x=2.3;if(s<0){m.scale.z=-1;m.scale.x=-1;}plane.add(m);}}
  // engines
  parts.engines=[];
  for(const s of [1,-1]){const eg=new THREE.Group();const prof=[];const Ln=2.6;for(let i=0;i<=30;i++){const t=i/30;let r=0.47*(1-0.18*Math.pow(t,2))*(t<0.06?0.93+t:1);prof.push(new THREE.Vector2(r,t*Ln));}
    const nac=new THREE.Mesh(new THREE.LatheGeometry(prof,48),nacMat);nac.rotation.z=Math.PI/2;eg.add(nac);
    const inner=new THREE.Mesh(new THREE.CylinderGeometry(0.43,0.43,0.35,40,1,true),darkMat);inner.rotation.z=Math.PI/2;inner.position.x=-0.15;eg.add(inner);
    const fan=new THREE.Mesh(new THREE.CircleGeometry(0.42,40),new THREE.MeshStandardMaterial({color:0x2a3038,roughness:0.4,metalness:0.8}));fan.rotation.y=Math.PI/2;fan.position.x=-0.3;eg.add(fan);
    const blades=new THREE.Group();for(let b=0;b<18;b++){const bl=new THREE.Mesh(new THREE.BoxGeometry(0.02,0.4,0.07),new THREE.MeshStandardMaterial({color:0x8a96a4,metalness:0.9,roughness:0.3}));bl.position.y=0.2;const piv=new THREE.Group();piv.add(bl);piv.rotation.x=b/18*Math.PI*2;bl.rotation.y=0.5;blades.add(piv);}blades.position.x=-0.27;eg.add(blades);eg.userData.blades=blades;
    const spin=new THREE.Mesh(new THREE.ConeGeometry(0.13,0.3,24),new THREE.MeshPhysicalMaterial({color:0x222831,metalness:0.6,roughness:0.3,clearcoat:1}));spin.rotation.z=-Math.PI/2;spin.position.x=-0.12;eg.add(spin);
    const ex=new THREE.Mesh(new THREE.ConeGeometry(0.28,0.7,32),darkMat);ex.rotation.z=Math.PI/2;ex.position.x=-2.9;eg.add(ex);
    // nacelle front points +x: lathe goes along +y -> rotated so +y→-x; so intake at x=0, exhaust at -Ln
    {const sec=[];for(let k=0;k<=4;k++){const t=k/4;sec.push({le:new THREE.Vector3(-0.55-t*0.35,0.3+t*0.5,0),chord:lerp(2.1,2.6,t),thick:0.07,camber:0});}const pyl=new THREE.Mesh(loft(sec,{vertical:true,ns:20}),nacMat);eg.add(pyl);}
    eg.position.set(2.05,-1.15,s*2.75);plane.add(eg);parts.engines.push(eg);}
  // lights
  const mkLight=(col,p,size=0.35)=>{const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d');const g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,'#fff');g.addColorStop(0.3,'rgba(255,255,255,.6)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,64,64);
    const s=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(c),color:col,blending:THREE.AdditiveBlending,depthWrite:false,transparent:true}));s.position.copy(p);s.scale.setScalar(size);plane.add(s);return s;};
  const tip=wsec[wsec.length-1].le;
  parts.navL=mkLight(new THREE.Color(4,0.3,0.3),new THREE.Vector3(tip.x-0.2,tip.y,tip.z+0.05));
  parts.navR=mkLight(new THREE.Color(0.3,4,0.6),new THREE.Vector3(tip.x-0.2,tip.y,-tip.z-0.05));
  parts.strobeL=mkLight(new THREE.Color(6,6,7),new THREE.Vector3(tip.x-0.5,tip.y,tip.z+0.05),0.9);
  parts.strobeR=mkLight(new THREE.Color(6,6,7),new THREE.Vector3(tip.x-0.5,tip.y,-tip.z-0.05),0.9);
  parts.beacon=mkLight(new THREE.Color(5,0.4,0.3),new THREE.Vector3(0.5,FUS.R+0.05,0),0.6);
  parts.tailStrobe=mkLight(new THREE.Color(6,6,7),new THREE.Vector3(FUS.L0+0.02,fusAt(FUS.L0).cy,0),0.7);
  parts.wingTipL=tip.clone();parts.wingSec=wsec;parts.paint=paint;parts.wingMat=wingMat;parts.finMat=finMat;
  plane.userData.parts=parts;
  plane.traverse(o=>{if(o.isMesh){o.castShadow=false;}});
  return plane;
}
export function animateLights(parts,t,boost=1){
  const blink=(p,ph)=>((t+ph)%1.2)<0.06?1:0;
  parts.strobeL.material.opacity=parts.strobeR.material.opacity=blink(0,0)*boost;
  parts.tailStrobe.material.opacity=blink(0,0.03);
  parts.beacon.material.opacity=0.2+0.8*Math.max(0,Math.sin(t*6.5));
  parts.engines.forEach(e=>e.userData.blades.rotation.x=t*14);
}
