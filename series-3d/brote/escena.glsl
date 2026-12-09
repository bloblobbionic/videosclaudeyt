// BROTE · escenas: 0 calle, 1 plaza, 2 (reservada), 3 habitación de noche, 4 puerta de noche
#define M_COB 10.
#define M_WALL 11.
#define M_BEAM 12.
#define M_ROOF 13.
#define M_WIN 14.
#define M_WOOD 15.
#define M_DRESS 20.
#define M_APRON 21.
#define M_SHIRT 22.
#define M_PANTS 23.
#define M_ROBE 24.
#define M_RED 25.
#define M_GREEN 26.
#define M_BED 27.
#define M_SHEET 28.
#define M_DRUM 29.
#define M_LEGPOV 30.
#define M_FLAME 101.
#define M_MOONWIN 102.

bool night(){ return uScene>=3; }
float tday(){ return uP0.z; }   // 0 mediodía, 1 atardecer, 2 amanecer

vec2 house(vec3 p, float id){
  float h = 5.5 + floor(hash1(id*3.1)*3.)*1.1;
  float w = 2.35;
  vec2 r = vec2(sdBox(p-vec3(0,h*.5,0), vec3(1.6,h*.5,w)), M_WALL);
  // ventanas hundidas
  vec3 q = p; q.z = mod(q.z+0.,1.55)-.775; q.y = mod(q.y-1.1, 1.8)-.9;
  float win = sdBox(q-vec3(-1.6,0,0), vec3(.12,.35,.28));
  if (p.y>1.2 && p.y<h-.4) r.x = max(r.x, -win);
  if (win<.001 && p.y>1.2) r.y = M_WIN;
  vec3 pr = p-vec3(0,h,0);
  r = U(r, vec2(sdRoof(pr.zyx, 2.5, 2.3, 1.75), M_ROOF));
  // alero de la planta alta
  r = U(r, vec2(sdBox(p-vec3(-.15,2.6,0), vec3(1.65,.12,w+.05)), M_BEAM));
  return r;
}
vec2 street(vec3 p){
  vec2 r = vec2(p.y, M_COB);
  // casas a ambos lados, repetidas en z
  vec3 q = p; float side = sign(q.x); q.x = abs(q.x)-5.6; float id = floor(q.z/5.)+side*17.;
  q.z = mod(q.z,5.)-2.5; q.y -= 0.;
  vec2 hs = house(q, id);
  r = U(r, hs);
  return r;
}
vec2 dancer(vec3 p, float id, float on, float lying){
  float ph = uT*5.5 + id*2.1;
  p.xz = rot(uT*(1.2+hash1(id)*1.5)*(hash1(id*7.)>.5?1.:-1.) + id)*p.xz;
  float fem = hash1(id*3.)>.5 ? 1. : 0.;
  float top = fem>.5 ? M_DRESS : (hash1(id*5.)>.5 ? M_SHIRT : M_GREEN);
  return fig(p, vec4(on*(1.-lying),0.,lying,0.), ph, top, fem>.5 ? M_APRON : M_PANTS, (fem>.5 ? 5. : floor(hash1(id*11.)*4.))+10.);
}
vec2 sceneStreet(vec3 p){
  vec2 r = street(p);
  // Frau Troffea (vestido rojo) en el centro
  vec3 q = p-vec3(0,0,0.);
  float dance = uP0.x, lie = uP0.w;
  vec3 qt = q; qt.xz = rot(uT*uP1.x)*qt.xz;
  r = U(r, fig(qt, vec4(dance*(1.-lie),0.,lie,0.), uT*6., M_RED, M_APRON, 5.+10.*floor(uP1.z+.5)));
  // marido gritando
  if (uP0.y>.5){
    vec3 qm = p-vec3(1.3,0,1.2); qm.xz = rot(-2.2)*qm.xz;
    r = U(r, fig(qm, vec4(0.,.8+.2*sin(uT*8.),0.,0.), uT, M_SHIRT, M_PANTS, 3.+20.));
    // vecinos mirando
    for(int i=ZERO;i<4;i++){ float fi=float(i);
      vec3 qv = p-vec3(-3.4+mod(fi,2.)*6.8, 0., -3.+fi*2.6); qv.xz = rot(qv.x>0.?-1.57:1.57)*qv.xz;
      r = U(r, fig(qv, vec4(0), 0., fi<2.?M_GREEN:M_DRESS, fi<2.?M_PANTS:M_APRON, fi<2.?fi:5.)); }
  }
  return r;
}
vec2 scenePlaza(vec3 p){
  vec2 r = vec2(p.y, M_COB);
  // casas alrededor (anillo cuadrado)
  vec3 q = p; q.xz = abs(q.xz); float side = q.x>q.z ? 1. : 0.; if (q.z>q.x) q.xz = q.zx;
  q.x -= 15.; float id = floor(q.z/5.)+side*31.; q.z = mod(q.z,5.)-2.5;
  r = U(r, house(q, id));
  // escenario de madera con músicos
  vec3 qs = p-vec3(0,0,-9.);
  if (uP0.y>.5){
    r = U(r, vec2(sdBox(qs-vec3(0,.5,0), vec3(3.2,.5,1.6)), M_WOOD));
    vec3 m1 = qs-vec3(-1.,1.,0.); r = U(r, fig(m1, vec4(0,.6+.4*abs(sin(uT*7.5)),0,0), uT, M_GREEN, M_PANTS, 23.));
    r = U(r, vec2(sdCylY((m1-vec3(.3,.95,.45)).xzy, .24, .18), M_DRUM));
    vec3 m2 = qs-vec3(1.,1.,0.); r = U(r, fig(m2, vec4(0,1.,0,0), uT, M_SHIRT, M_PANTS, 12.));
    r = U(r, vec2(sdCap(m2, vec3(.1,1.55,.25), vec3(.1,1.1,.9), .04), M_WOOD));
  }
  // médicos con túnica negra
  if (uP1.x>.5){
    for(int i=ZERO;i<2;i++){ vec3 qd = p-vec3(-1.+2.*float(i),0.,5.5);
      r = U(r, fig(qd, vec4(0,float(i)*.7,0,0), 0., M_ROBE, M_ROBE, 3.)); }
  }
  // bailarines en rejilla (densidad uP0.x)
  vec2 cell = floor((p.xz+vec2(0.,-1.))/2.3); vec3 qd = p; qd.xz = mod(p.xz+vec2(0.,-1.),2.3)-1.15;
  float id2 = cell.x*7.3+cell.y*13.1;
  if (abs(cell.x)<4.5 && cell.y>-3.5 && cell.y<2.5 && hash1(id2)<uP0.x){
    qd.xz += (vec2(hash1(id2*2.),hash1(id2*3.))-.5)*.5;
    float lying = hash1(id2*5.)<uP0.w ? 1. : 0.;
    r = U(r, dancer(qd, id2, 1., lying));
  }
  return r;
}
vec2 sceneRoom(vec3 p){
  vec2 r = vec2(p.y, M_WOOD);
  r = U(r, vec2(-sdBox(p-vec3(0,1.6,0), vec3(2.6,1.6,3.)), M_WALL));
  r = U(r, vec2(sdBox(p-vec3(-2.62,1.8,-1.), vec3(.05,.45,.35)), M_MOONWIN));
  // cama contra el fondo
  r = U(r, vec2(sdBox(p-vec3(1.4,.25,-1.8), vec3(.9,.25,1.1)), M_BED));
  r = U(r, vec2(sdRBox(p-vec3(1.4,.56,-1.8), vec3(.85,.09,1.05), .07), M_SHEET));
  // mesa y vela
  r = U(r, vec2(sdBox(p-vec3(-1.6,.7,1.6), vec3(.5,.04,.4)), M_BEAM));
  r = U(r, vec2(sdBox(p-vec3(-1.6,.33,1.6), vec3(.06,.33,.06)), M_BEAM));
  r = U(r, vec2(sdCylY(p-vec3(-1.6,.86,1.6), .05, .12), M_SHEET));
  vec3 fl = p-vec3(-1.6,1.04,1.6); fl.x += sin(uT*9.)*.01;
  r = U(r, vec2(length(fl*vec3(1.,.55,1.))-.035, M_FLAME));
  // puerta en la pared del fondo
  r = U(r, vec2(sdBox(p-vec3(-.6,1.1,-2.98), vec3(.6,1.1,.06)), M_BEAM));
  // tú (camisa mostaza), el pie izquierdo sigue el ritmo solo
  vec3 q = p-vec3(.3,0,-.4);
  r = U(r, fig(q, vec4(-uP0.x,0,0,0), uT, M_SHIRT, M_PANTS, 1.+10.*floor(uP0.y+.5)));
  return r;
}
vec2 sceneDoor(vec3 p){
  vec2 r = vec2(p.y, M_WOOD);
  // pared con hueco de puerta en z=0
  float wall = sdBox(p-vec3(0,1.6,0), vec3(4.,1.6,.15));
  float hole = sdBox(p-vec3(0,1.1,0), vec3(.62,1.1,.4));
  r = U(r, vec2(max(wall,-hole), M_WALL));
  // hoja de la puerta, abierta uP0.x
  vec3 qd = p-vec3(.6,0,0); qd.xz = rot(uP0.x*1.7)*qd.xz;
  r = U(r, vec2(sdBox(qd-vec3(-.6,1.1,.0), vec3(.6,1.1,.05)), M_BEAM));
  // calle detrás
  vec3 qs = p-vec3(0,0,-1.); r = U(r, vec2(p.y+.0, M_COB));
  vec3 qh = p-vec3(0,0,-9.); r = U(r, vec2(sdBox(qh-vec3(0,3.,0), vec3(9.,3.,1.)), M_WALL));
  // Frau Troffea en el umbral, tendiendo la mano
  if (uP0.y>.5){
    vec3 qt = p-vec3(0,0,-1.2+uP0.w*.5);
    r = U(r, fig(qt, vec4(.25*uP1.y,uP1.x,0.,0.), uT*6., M_RED, M_APRON, 5.+10.*floor(uP1.z+.5)));
  }
  return r;
}
vec2 map(vec3 p){
  if (uScene==0) return sceneStreet(p);
  if (uScene==1) return scenePlaza(p);
  if (uScene==3) return sceneRoom(p);
  return sceneDoor(p);
}
vec3 albedo(float m, vec3 p, vec3 n){
  if (m==M_FLAME) return vec3(3.,1.8,.6);
  if (m==M_MOONWIN) return vec3(.35,.55,1.)*1.4;
  if (m==M_COB){ vec2 g = p.xz*vec2(2.2,3.); g.x += floor(g.y)*.5; vec2 f = fract(g)-.5;
    float e = smoothstep(.42,.5,max(abs(f.x),abs(f.y)));
    vec3 c = mix(vec3(.42,.38,.33), vec3(.3,.27,.24), hash2(floor(g))); c = mix(c, vec3(.12,.1,.09), e);
    float bl = uScene==1 ? smoothstep(.78,.84,noise(p.xz*2.1))*step(length(p.xz-vec2(0,-1)),9.)*uP0.x : 0.;
    if (uScene==0) bl = smoothstep(.6,.66,noise(p.xz*2.5))*step(length(p.xz),1.4)*uP1.w;
    return mix(c, vec3(.22,.02,.02), bl*.8); }
  if (m==M_WALL){ if (uScene==3){ return vec3(.5,.45,.4)*(.92+.08*noise(p.xy*2.+p.z)); }
    vec3 c = vec3(.86,.8,.66);
    // entramado de madera
    vec3 l = p; float bx = abs(fract(l.z/1.55)-.5), by = abs(fract((l.y-.2)/2.4)-.5);
    float diag = abs(fract((l.z+l.y)/2.2)-.5);
    if (bx>.46 || by>.47 || (diag<.03 && l.y>2.7)) c = vec3(.25,.15,.09);
    return c; }
  if (m==M_BEAM) return vec3(.25,.15,.09);
  if (m==M_ROOF) return vec3(.5,.2,.13)*(.8+.2*step(.5,fract(p.y*5.)));
  if (m==M_WIN) return vec3(.04,.04,.05);
  if (m==M_WOOD) return mix(vec3(.42,.28,.16), vec3(.36,.23,.13), step(.5,fract(p.x*2.)));
  if (m==M_DRESS) return vec3(.32,.36,.52);
  if (m==M_APRON) return vec3(.78,.74,.64);
  if (m==M_SHIRT) return uScene==3 ? vec3(.8,.55,.15) : vec3(.7,.6,.42);
  if (m==M_PANTS) return vec3(.28,.22,.18);
  if (m==M_ROBE) return vec3(.06,.06,.07);
  if (m==M_RED) return vec3(.62,.1,.08);
  if (m==M_GREEN) return vec3(.3,.45,.3);
  if (m==M_BED) return vec3(.35,.23,.13);
  if (m==M_SHEET) return vec3(.82,.8,.74);
  if (m==M_DRUM) return vec3(.7,.55,.35);
  if (m==M_LEGPOV) return vec3(.55,.42,.25);
  if (m==M_SHOE) return uScene==3 ? vec3(.2,.12,.07) : vec3(.42,.03,.02);  // zapatos empapados de sangre
  if (m==M_SKIN) return vec3(.9,.7,.56);
  if (m==M_HEAD) return headCol(vec3(.9,.7,.56)*(uScene>=3?.9:1.));
  return vec3(.5);
}
float reflectivity(float m){ return 0.; }
vec3 sunDir(){ float d = tday(); return normalize(d<.5 ? vec3(.5,.9,.35) : d<1.5 ? vec3(.9,.25,.2) : vec3(-.8,.3,.3)); }
vec3 sunCol(){ float d = tday(); return d<.5 ? vec3(1.6,1.25,.85) : d<1.5 ? vec3(1.5,.6,.3) : vec3(1.,.75,.6); }
vec3 sky(vec3 rd){
  if (night()) return vec3(.02,.03,.07);
  float d = tday(); vec3 top = d<.5 ? vec3(.55,.65,.75) : d<1.5 ? vec3(.25,.18,.3) : vec3(.5,.55,.7);
  vec3 hor = d<.5 ? vec3(1.,.82,.55) : d<1.5 ? vec3(1.,.45,.2) : vec3(1.,.7,.55);
  return mix(hor, top, clamp(rd.y*2.,0.,1.));
}
vec4 fogp(){ if (night()) return vec4(.015,.02,.05,.06); float d=tday(); return vec4(d<.5?vec3(.9,.75,.55):d<1.5?vec3(.6,.3,.2):vec3(.8,.65,.55), .018); }
vec3 light(vec3 p, vec3 n, vec3 rd, vec3 alb, float m){
  vec3 col;
  if (!night()){
    vec3 L = sunDir(); float dif = max(dot(n,L),0.); float sh = dif>0. ? softShadow(p+n*.01, L, .02, 20.) : 0.;
    col = alb*(sunCol()*dif*sh + mix(vec3(.25,.2,.25), vec3(.45,.5,.6), n.y*.5+.5)*.55);
  } else {
    // luna azul + vela/luz cálida
    vec3 L = normalize(vec3(-.8,.5,-.3)); float dif = max(dot(n,L),0.);
    col = alb*(vec3(.2,.28,.55)*dif + vec3(.12,.13,.22));
    vec3 lp = uScene==3 ? vec3(-1.6,1.25,1.6) : vec3(0.,2.6,2.);
    vec3 lc = uScene==3 ? vec3(3.2,1.8,.8) : vec3(.9,.55,.3)*2.8;
    vec3 ld = lp-p; float dd = length(ld); ld/=dd;
    float s2 = uScene==3 ? 1. : softShadow(p+n*.01, ld, .02, dd-.1);
    col += alb*lc*max(dot(n,ld),0.)*s2/(1.+dd*dd*.35)*(1.+.08*sin(uT*13.));
    if (uScene==4){ // luz de luna desde la calle
      vec3 l2 = normalize(vec3(.2,.6,-1.)); col += alb*vec3(.3,.45,.9)*max(dot(n,l2),0.)*softShadow(p+n*.01,l2,.02,10.); }
  }
  return col;
}
