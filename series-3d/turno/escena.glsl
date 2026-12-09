// TURNO DE NOCHE · 0 exterior de la gasolinera, 1 interior de la tienda
// uP0: x = aparece el surtidor 7, y = hombre en el 7, z = luces parpadean, w = Bruno en la ventanilla
// uP1: x = Bruno golpea, y = reflejo quieto visible, z = cara de Bruno (0/1), w = -
#define M_ASPH 10.
#define M_CONC 11.
#define M_CANOPY 12.
#define M_PUMP 13.
#define M_ISLAND 14.
#define M_SHOPW 15.
#define M_GLASS 16.
#define M_TILE 17.
#define M_COUNTER 18.
#define M_SHELF 19.
#define M_REG 20.
#define M_DARK 21.
#define M_JACKET 22.
#define M_PANTS 23.
#define M_PALE 24.
#define M_PROD 25.
#define M_RAIL 26.
#define M_LAMP 100.
#define M_SCREEN 101.
#define M_SIGN 102.
#define M_WARM 103.
#define M_STREET 104.

float seg(vec2 uv, int d){
  int m = d==0?119: d==1?36: d==2?93: d==3?109: d==4?46: d==5?107: d==6?123: d==7?37: d==8?127: d==9?111: 8;
  float w = .08; float on = 0.;
  if ((m&1)!=0 && abs(uv.y-.5)<w && abs(uv.x)<.25) on=1.;
  if ((m&2)!=0 && abs(uv.x+.25)<w && uv.y>0. && uv.y<.5) on=1.;
  if ((m&4)!=0 && abs(uv.x-.25)<w && uv.y>0. && uv.y<.5) on=1.;
  if ((m&8)!=0 && abs(uv.y)<w && abs(uv.x)<.25) on=1.;
  if ((m&16)!=0 && abs(uv.x+.25)<w && uv.y<0. && uv.y>-.5) on=1.;
  if ((m&32)!=0 && abs(uv.x-.25)<w && uv.y<0. && uv.y>-.5) on=1.;
  if ((m&64)!=0 && abs(uv.y+.5)<w && abs(uv.x)<.25) on=1.;
  return on;
}
float lampsOn(){ return uP0.z>0. ? step(.3, hash1(floor(uT*12.))) : 1.; }
vec2 pump(vec3 p){
  vec2 r = vec2(sdRBox(p-vec3(0,.95,0), vec3(.42,.95,.28), .05), M_PUMP);
  r = U(r, vec2(sdBox(p-vec3(0,1.45,.29), vec3(.25,.14,.02)), M_SCREEN));
  r = U(r, vec2(sdBox(p-vec3(0,.12,0), vec3(.8,.12,.5)), M_ISLAND));
  r = U(r, vec2(sdCap(p, vec3(.43,1.1,.1), vec3(.55,.6,.25), .04), M_DARK));
  return r;
}
vec2 sceneOut(vec3 p){
  vec2 r = vec2(p.y, abs(p.z)<5. && abs(p.x)<10. ? M_CONC : M_ASPH);
  // marquesina
  r = U(r, vec2(sdBox(p-vec3(0,4.6,0), vec3(9.,.3,4.)), M_CANOPY));
  vec3 lq = p; lq.x = mod(lq.x+1.5,3.)-1.5; lq.z = mod(lq.z+1.,2.)-1.;
  if (abs(p.x)<8.5 && abs(p.z)<3.5) r = U(r, vec2(sdBox(lq-vec3(0,4.29,0), vec3(.5,.03,.3)), lampsOn()>.5 ? M_LAMP : M_DARK));
  vec3 pq = p; pq.x = abs(pq.x)-8.5; r = U(r, vec2(sdBox(pq-vec3(0,2.2,0), vec3(.25,2.2,.25)), M_CANOPY));
  // surtidores 1-6 (y el 7, fuera de la marquesina)
  float id = clamp(floor((p.x+7.5)/2.5), 0., 5.); vec3 q = p-vec3(-6.25+id*2.5,0,0);
  r = U(r, pump(q));
  if (uP0.x>.5) r = U(r, pump(p-vec3(9.9,0,0)));
  // tienda
  vec3 s = p-vec3(0,0,9.);
  float shop = sdBox(s-vec3(0,1.8,0), vec3(7.,1.8,3.));
  r = U(r, vec2(shop, M_SHOPW));
  r = U(r, vec2(sdBox(s-vec3(-3.5,1.6,-3.), vec3(2.5,.85,.04)), M_WARM));   // escaparate iluminado
  r = U(r, vec2(sdBox(s-vec3(1.3,1.45,-3.), vec3(.5,.45,.05)), M_WARM));    // ventanilla
  r = U(r, vec2(sdBox(s-vec3(0,3.75,-3.), vec3(1.6,.35,.08)), M_SIGN));     // cartel 24H
  // autovía detrás
  vec3 rd = p-vec3(0,0,-24.); r = U(r, vec2(sdBox(rd-vec3(0,.5,3.5), vec3(80.,.25,.05)), M_RAIL));
  vec3 fp = p; fp.x = mod(fp.x+15.,30.)-15.; r = U(r, vec2(sdCap(fp-vec3(0,0,-20.5), vec3(0), vec3(0,7,0), .1), M_DARK));
  r = U(r, vec2(sdBox(fp-vec3(0,7.,-20.), vec3(.4,.08,.2)), M_STREET));
  // hombre junto al 7
  if (uP0.y>.5){ vec3 m = p-vec3(9.9,0,1.1); r = U(r, fig(m, vec4(0), 0., M_JACKET, M_PANTS, 23.)); }
  return r;
}
vec2 sceneIn(vec3 p){
  vec2 r = vec2(p.y, M_TILE);
  r = U(r, vec2(3. - p.y, M_SHOPW));
  // paredes con escaparate (x -4.5..-.5) y ventanilla (x .8..1.8) en la pared frontal z=0
  float wall = max(-sdBox(p-vec3(0,1.5,4.), vec3(5.,1.5,4.)), sdBox(p-vec3(0,1.5,4.), vec3(5.15,1.65,4.15)));
  float win = sdBox(p-vec3(-2.5,1.7,0), vec3(2.,.9,.3));
  float hatch = sdBox(p-vec3(1.3,1.45,0), vec3(.5,.45,.3));
  wall = max(wall, -min(win,hatch));
  r = U(r, vec2(wall, M_SHOPW));
  r = U(r, vec2(sdBox(p-vec3(-2.5,1.7,0.), vec3(2.,.9,.02)), M_GLASS));
  r = U(r, vec2(sdBox(p-vec3(1.3,1.0,.15), vec3(.6,.03,.25)), M_COUNTER)); // repisa de la ventanilla
  // mostrador y caja
  r = U(r, vec2(sdBox(p-vec3(1.,.55,2.2), vec3(2.,.55,.4)), M_COUNTER));
  r = U(r, vec2(sdRBox(p-vec3(2.3,1.25,2.2), vec3(.3,.15,.25), .03), M_REG));
  r = U(r, vec2(sdBox(p-vec3(2.3,1.48,2.05), vec3(.22,.12,.02)), M_SCREEN));
  // estanterías al fondo
  vec3 sh = p-vec3(0,0,6.5); sh.x = mod(sh.x+1.6,3.2)-1.6;
  r = U(r, vec2(sdBox(sh-vec3(0,.9,0), vec3(1.2,.9,.3)), M_SHELF));
  vec3 pr = sh; pr.y = mod(pr.y,.45)-.25; pr.x = mod(pr.x+.15,.3)-.15;
  if (p.y<1.7 && p.y>.1) r = U(r, vec2(sdBox(pr-vec3(0,0,-.3), vec3(.1,.13,.06)), M_PROD));
  // lámparas del techo
  vec3 l = p; l.x = mod(l.x+1.5,3.)-1.5; r = U(r, vec2(sdBox(l-vec3(0,2.97,3.), vec3(.6,.03,.15)), lampsOn()>.5 ? M_LAMP : M_DARK));
  // Bruno al otro lado de la ventanilla
  if (uP0.w>.5){
    vec3 b = p-vec3(1.3,0,-.55); float k = uP1.x*max(0.,sin(uT*9.));
    r = U(r, fig(b, vec4(0,.75+.25*k,0,0), 0., M_JACKET, M_PANTS, 1.+10.*floor(uP1.z+.5)));
  }
  // su reflejo, quieto, solo en el cristal
  if (gRefl>.5 && uP1.y>.5){
    vec3 g = p-vec3(-2.6,0,1.3); g.xz = rot(PI)*g.xz;
    r = U(r, fig(g, vec4(0), 0., M_JACKET, M_PANTS, 21.));
  }
  return r;
}
vec2 map(vec3 p){ return uScene==0 ? sceneOut(p) : sceneIn(p); }
vec3 albedo(float m, vec3 p, vec3 n){
  if (m==M_LAMP) return vec3(2.4,2.5,2.5);
  if (m==M_WARM) return vec3(1.3,1.15,.8);
  if (m==M_SIGN) { vec2 uv = (p.xy-vec2(-.6,3.75))/.5; float d = seg(uv-vec2(-.5,0.),2)+seg(uv-vec2(.25,0.),4); return d>.5 ? vec3(2.5,.4,.3) : vec3(.6,.05,.05); }
  if (m==M_STREET) return vec3(2.,1.2,.4);
  if (m==M_SCREEN){
    if (uScene==0){ // número del surtidor
      float id = p.x>8.8 ? 6. : clamp(floor((p.x+7.5)/2.5),0.,5.); float cx = id>5.5 ? 9.9 : -6.25+id*2.5;
      vec2 uv = vec2(p.x-cx, p.y-1.45)/.2; return seg(uv,int(id+1.5))>.5 ? (id>5.5? vec3(2.5,.3,.2) : vec3(.3,2.,.6)) : vec3(.02,.06,.04); }
    return vec3(.1,.5,.25);
  }
  if (m==M_ASPH) { vec3 c = vec3(.13,.13,.14)*(.8+.2*noise(p.xz*2.));
    if (p.z<-21. && p.z>-27. && abs(mod(p.x,6.)-3.)<1.5 && abs(p.z+24.)<.08) c = vec3(.8);
    return c; }
  if (m==M_CONC) return vec3(.42,.42,.43)*(.9+.1*noise(p.xz*3.));
  if (m==M_CANOPY) return p.y>4.25 && p.y<4.35 ? vec3(.8,.1,.08) : vec3(.85,.86,.88);
  if (m==M_PUMP) return vec3(.82,.83,.85);
  if (m==M_ISLAND) return vec3(.7,.6,.15);
  if (m==M_SHOPW) return uScene==0 ? vec3(.75,.74,.7) : vec3(.72,.74,.7);
  if (m==M_GLASS) return vec3(.02,.03,.06);
  if (m==M_TILE) { vec2 g = floor(p.xz*2.); return mod(g.x+g.y,2.)<1. ? vec3(.75,.75,.72) : vec3(.6,.62,.62); }
  if (m==M_COUNTER) return vec3(.55,.12,.1);
  if (m==M_SHELF) return vec3(.6,.62,.65);
  if (m==M_PROD) { float h = hash2(floor(p.xy*vec2(3.3,2.2))); return h<.3?vec3(.8,.2,.15):h<.6?vec3(.2,.4,.7):vec3(.85,.75,.2); }
  if (m==M_REG) return vec3(.15,.16,.18);
  if (m==M_DARK) return vec3(.06);
  if (m==M_RAIL) return vec3(.5,.52,.55);
  if (m==M_JACKET) return vec3(.12,.18,.3);
  if (m==M_PANTS) return vec3(.15,.15,.17);
  if (m==M_SHOE) return vec3(.08);
  vec3 skin = (uScene==0 || uP0.w>.5) ? vec3(.86,.86,.84) : vec3(.88,.7,.58);   // pálidos
  if (m==M_SKIN) return skin;
  if (m==M_HEAD){ vec3 c = headCol(skin); if (gFace>1.5 && gHead.z>.1 && abs(gHead.y+.075)<.03 && abs(gHead.x)<.05) c = vec3(.35,.2,.5); return c; } // labios morados
  return vec3(.5);
}
float reflectivity(float m){ return m==M_GLASS ? .75 : 0.; }
vec3 sky(vec3 rd){ return mix(vec3(.02,.025,.05), vec3(.05,.06,.12), clamp(rd.y*3.,0.,1.)); }
vec4 fogp(){ return uScene==0 ? vec4(.02,.025,.05,.035) : vec4(.02,.025,.05,.0); }
vec3 light(vec3 p, vec3 n, vec3 rd, vec3 alb, float m){
  vec3 col = alb*vec3(.03,.04,.08);
  float on = lampsOn();
  if (uScene==0){
    // luz de la marquesina (sobre los surtidores)
    vec3 lp = vec3(clamp(p.x,-7.5,7.5), 4.1, clamp(p.z,-3.,3.)); vec3 ld = lp-p; float d = length(ld); ld/=d;
    float sh = d<5. ? softShadow(p+n*.02, ld, .03, d-.2) : 1.;
    col += alb*vec3(.9,.95,1.)*max(dot(n,ld),0.)*sh*2.6/(1.+d*d*.12)*on;
    col += alb*vec3(.22,.24,.3)*(n.z*.4+.6)*on*step(abs(p.x),11.)*step(abs(p.z),7.);
    // tienda
    vec3 l2 = vec3(-2.,1.8,5.5)-p; float d2 = length(l2); col += alb*vec3(1.,.85,.6)*max(dot(n,l2/d2),0.)*1.2/(1.+d2*d2*.08);
    // farolas
    vec3 l3 = vec3(30.*floor((p.x+15.)/30.),6.8,-20.)-p; float d3 = length(l3); col += alb*vec3(1.,.6,.25)*max(dot(n,l3/d3),0.)*2./(1.+d3*d3*.05);
  } else {
    vec3 lp = vec3(clamp(p.x,-3.,3.), 2.8, 3.); vec3 ld = lp-p; float d = length(ld); ld/=d;
    float sh = 1.;
    col += alb*vec3(.95,1.,1.)*max(dot(n,ld),0.)*sh*1.8/(1.+d*d*.15)*on;
    col += alb*vec3(.08,.1,.15);
    // pantalla de la caja
    vec3 l4 = vec3(2.3,1.48,1.9)-p; float d4 = length(l4); col += alb*vec3(.2,.9,.4)*max(dot(n,l4/d4),0.)*.25/(1.+d4*d4*6.);
    // Bruno, iluminado desde la marquesina de fuera
    if (p.z<0.) { vec3 l5 = normalize(vec3(.3,1.,-1.)); col += alb*vec3(.6,.65,.8)*max(dot(n,l5),0.)*.8; }
  }
  return col;
}
