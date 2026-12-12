import * as T from "three";

// Orthographic projection keeps the labels readable when the camera turns.
window.paperScene = function (host, labels) {
  const scene = new T.Scene();
  const camera = new T.OrthographicCamera(-7,7,5,-5,.1,80);
  const canvas = host.querySelector("canvas");
  const ctx=canvas.getContext("webgl2",{alpha:true,antialias:true});
  const renderer=ctx ? new T.WebGLRenderer({canvas,context:ctx,alpha:true,antialias:true}) : null;
  const V=(...v)=>new T.Vector3(...v);
  const colors={idle:0x79a89a,active:0xffce70,veto:0xff7863,done:0x75edbc};
  const points={
    director:V(-4.65,0,-3.65),craft:V(-1.55,0,-3.65),final:V(1.55,0,-3.65),
    repair:V(4.65,0,-3.65),split:V(0,0,-1.62),
    fidelity:V(-4.65,0,.12),integrity:V(-1.55,0,.12),voice:V(1.55,0,.12),reader:V(4.65,0,.12),
    record:V(0,0,3.8),approved:V(-4.65,0,3.8)
  };
  const tracks={}, platforms={}, carriers=[];
  const light=new T.DirectionalLight(0xfff4e3,2.4);
  light.position.set(-5,12,4);
  scene.add(light,new T.HemisphereLight(0xe4fff6,0x405655,1.7));
  const mesh=(geometry,material,parent=scene)=>{
    const part=new T.Mesh(geometry,material);
    parent.add(part);
    return part;
  };
  const flat=(color,opacity=1)=>new T.MeshBasicMaterial({color,opacity,transparent:opacity<1});
  const metal=color=>new T.MeshStandardMaterial({color,roughness:.43,metalness:.25});
  const grid=[];
  for(let x=-21;x<=21;x++)for(let z=-19;z<=19;z++)grid.push(x*.48,-.35,z*.48);
  const floor=new T.BufferGeometry();
  floor.setAttribute("position",new T.Float32BufferAttribute(grid,3));
  scene.add(new T.Points(floor,new T.PointsMaterial({color:0xb8e6d5,size:1.55,transparent:true,opacity:.23,sizeAttenuation:false})));
  function link(id,a,...rest){
    const curve=new T.CatmullRomCurve3([a,...rest].map(p=>p.clone().setY(.03)));
    const line=mesh(new T.TubeGeometry(curve,64,.026,7,false),flat(0x49786a));
    tracks[id]={curve,line};
  }
  const p=points;
  link("craft",p.director,p.craft);
  link("final",p.craft,p.final);
  link("first",p.final,p.split);
  link("again",p.repair,V(3,0,-1.85),p.split);
  for(const name of ["fidelity","integrity","voice","reader"]){
    const end=p[name];
    link("in"+name,p.split,V(end.x*.83,0,-1.4),end);
    link("out"+name,end,V(end.x*.85,0,2.65),p.record);
  }
  link("repair",p.record,V(5.5,0,3.8),V(6,0,3),V(6,0,-3),p.repair);
  link("approved",p.record,p.approved);
  function ring(parent,r,y,mat,thickness=.025){
    const part=mesh(new T.TorusGeometry(r,thickness,8,64),mat,parent);
    part.rotation.x=Math.PI/2;
    part.position.y=y;
    return part;
  }
  const texture=document.createElement("canvas");
  texture.width=texture.height=128;
  const brush=texture.getContext("2d");
  const fade=brush.createRadialGradient(64,64,0,64,64,64);
  fade.addColorStop(0,"#fff");
  fade.addColorStop(.4,"rgba(255,255,255,.52)");
  fade.addColorStop(1,"rgba(255,255,255,0)");
  brush.fillStyle=fade;
  brush.fillRect(0,0,128,128);
  const map=new T.CanvasTexture(texture);
  function halo(group,size,color,opacity,blend){
    const material=new T.MeshBasicMaterial({map,color,transparent:true,opacity,depthWrite:false,blending:blend});
    const disc=mesh(new T.PlaneGeometry(size,size),material,group);
    disc.rotation.x=-Math.PI/2;
    return disc;
  }
  for(const [key,point] of Object.entries(points)){
    if(key==="split") continue;
    const g=new T.Group();
    g.position.copy(point);
    scene.add(g);
    const shadow=halo(g,2.4,0x000000,.85,T.NormalBlending);
    shadow.position.set(.13,-.09,.24);
    const glow=halo(g,3.2,0xf5bd74,.3,T.AdditiveBlending);
    glow.position.y=.2;
    const accent=flat(colors.idle);
    mesh(new T.CylinderGeometry(.62,.69,.34,48),metal(0x16483d),g).position.y=.16;
    ring(g,.665,.08,metal(0x638d76),.024);
    mesh(new T.CylinderGeometry(.51,.55,.20,48),metal(0x236155),g).position.y=.40;
    mesh(new T.CylinderGeometry(.41,.44,.03,48),metal(0x103631),g).position.y=.51;
    ring(g,.61,.32,accent,.022);
    ring(g,.46,.52,accent,.034);
    const dot=mesh(new T.OctahedronGeometry(.15),accent,g);
    dot.position.y=.62;
    const pulse=ring(g,.76,.14,flat(colors.active,.45),.02);
    const meter=ring(g,.77,.30,flat(0xffdd9c),.045);
    // Torus indices are ordered by cross-section. Regroup them by arc segment.
    const idx=meter.geometry.index.array;
    const ordered=[];
    for(let i=0;i<64;i++) for(let j=0;j<8;j++){
      const n=(j*64+i)*6;
      ordered.push(...idx.slice(n,n+6));
    }
    meter.geometry.setIndex(ordered);
    platforms[key]={accent,dot,pulse,glow,meter};
  }
  // Each sheet has thickness, a binding edge and printed lines on its face.
  for(let i=0;i<4;i++){
    const page=new T.Group();
    scene.add(page);
    const paper=flat(0xfff2c5);
    mesh(new T.BoxGeometry(.61,.81,.039),paper,page);
    const ink=flat(0x46534a);
    for(let n=0;n<6;n++){
      const len=[.24,.43,.43,.39,.42,.28][n];
      mesh(new T.BoxGeometry(len,n===0?.054:.025,.012),ink,page).position.set(-.217+len/2,.27-n*.095,.025);
    }
    const trail=Array.from({length:10},(_,i)=>mesh(new T.SphereGeometry(.055-i*.004,8,6),flat(0xffdc86,1-i*.085)));
    carriers.push({page,paper,trail});
  }
  let angle=-.10, width,height, last;
  const svgNS="http://www.w3.org/2000/svg";
  let svg;
  if(!renderer){
    svg=document.createElementNS(svgNS,"svg");
    host.insertBefore(svg,host.firstChild);
    document.getElementById("hint").textContent="Flat preview · Select a stage to seek";
  }
  function project(v){
    const pt=v.clone().project(camera);
    return [(pt.x+1)*width/2,(1-pt.y)*height/2];
  }
  function draw(state){
    last=state;
    const {time,states,sheets,lit}=state;
    for(const [name,platform] of Object.entries(platforms)){
      const mode=states[name]||"idle";
      platform.accent.color.setHex(colors[mode]);
      platform.glow.material.color.copy(platform.accent.color);
      platform.glow.material.opacity=mode==="active"?.68:mode==="veto"?.4:mode==="done"?.16:.025;
      platform.meter.visible=mode==="active";
      const progress=state.meters[name]||0;
      platform.meter.geometry.setDrawRange(0,Math.floor(progress*64)*8*6);
      platform.pulse.visible=mode==="active";
      platform.pulse.scale.setScalar(1+.15*Math.sin(time*.004));
      platform.dot.rotation.y=time*.0015;
      const label=labels[name];
      label.dataset.state=mode;
      const [x,y]=project(points[name]);
      label.style.left=x+"px";
      label.style.top=y+Math.min(16,width*.024)+"px";
    }
    for (const [id,{line}] of Object.entries(tracks)) {
      line.material.color.setHex(colors[lit[id]]||0x48786e);
    }
    carriers.forEach(({page,paper,trail},i)=>{
      const item=sheets[i];
      page.visible=!!item;
      trail.forEach(dot=>dot.visible=!!item);
      if(!item) return;
      const curve=tracks[item.path]?.curve;
      const pos=curve?curve.getPointAt(item.progress):points[item.path];
      page.position.copy(pos);
      page.position.y=1.22+.09*Math.sin(time*.003+i)+.45*Math.sin(Math.PI*item.progress);
      page.rotation.set(-.66,.08*Math.sin(time*.002),-.16+.08*Math.sin(time*.003));
      page.scale.setScalar(width<480?1.18:1);
      paper.color.setHex(item.red?0xffab90:0xffefb8);
      trail.forEach((dot,j)=>{
        dot.visible=!!curve && item.progress<1 && item.progress>.03;
        if(!dot.visible)return;
        dot.position.copy(curve.getPointAt(Math.max(0,item.progress-(j+1)*.025)));
        dot.position.y=page.position.y-.035*(j+1);
        dot.material.color.setHex(item.red?colors.veto:colors.active);
      });
    });
    if(renderer)renderer.render(scene,camera);
    else {
      svg.replaceChildren();
      function shape(type,attrs){
        const el=document.createElementNS(svgNS,type);
        for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v);
        svg.append(el);
      }
      for(const {curve,line} of Object.values(tracks)){
        shape("polyline",{points:curve.getPoints(48).map(p=>project(p).join(",")).join(" "),fill:"none",stroke:"#"+line.material.color.getHexString(),"stroke-width":2});
      }
      for(const [name,platform] of Object.entries(platforms)){
        const [cx,cy]=project(points[name]);
        shape("circle",{cx,cy,r:10,fill:"#17433b",stroke:"#"+platform.accent.color.getHexString(),"stroke-width":2});
      }
      for(const {page} of carriers)if(page.visible){
        const [x,y]=project(page.position);
        shape("rect",{x:x-6,y:y-8,width:12,height:16,fill:"#fff0bc"});
      }
    }
  }
  function resize(){
    width=host.clientWidth;
    height=host.clientHeight;
    if(!width||!height)return;
    const half=6.9+Math.abs(angle)*1.9;
    const vertical=Math.max(4.83,Math.min(5.35,half*height/width)) + Math.abs(angle)*1.5;
    Object.assign(camera,{left:-half,right:half,top:vertical,bottom:-vertical});
    camera.position.set(Math.sin(angle)*10,14,Math.cos(angle)*10);
    camera.lookAt(0,0,0);
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld();
    if(renderer){
      renderer.setPixelRatio(Math.min(2,window.devicePixelRatio));
      renderer.setSize(width,height,false);
    }
    if(last)draw(last);
  }
  let drag;
  host.onpointerdown=e=>{
    if(e.target.closest("button"))return;
    host.setPointerCapture(e.pointerId);
    drag=[e.clientX,angle];
  };
  host.onpointermove=e=>{
    if(!drag)return;
    angle=T.MathUtils.clamp(drag[1]-(e.clientX-drag[0])*.003,-.27,.27);
    resize();
  };
  host.onlostpointercapture=()=>drag=null;
  document.getElementById("reset").onclick=()=>{angle=-.10;resize()};
  new ResizeObserver(resize).observe(host);
  resize();
  return draw;
};
