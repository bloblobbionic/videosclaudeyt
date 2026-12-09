// LA HORA DE LAS LUCES · parking subterráneo (una sola escena con parámetros)
// uP0: x = las tiras con z < x están apagadas, y = apagón total (0-1), z = número de planta, w = parpadeo
// uP1: x = gente de pie (0 tumbados -> 1 de pie), y = hombre del traje, z = Iris corre, w = Iris tiende la mano / móvil
// uP2: xy = posición de Iris (x,z), z = cara de Iris (0 normal 1 asustada), w = gente visible
#define M_FLOOR 10.
#define M_COL 11.
#define M_CEIL 12.
#define M_WALL 13.
#define M_CAR 14.
#define M_GLASS 15.
#define M_HOOD 20.
#define M_SUIT 21.
#define M_JEANS 22.
#define M_C1 23.
#define M_C2 24.
#define M_C3 25.
#define M_SPK 26.
#define M_LAMP 100.
#define M_EXIT 101.
#define M_PHONE 102.
#define M_LAMPOFF 27.

float ramp(vec3 p){ // suelo con rampa hacia abajo en z>12 (carril central)
  float k = clamp((p.z-12.)*.18, 0., 3.5);
  return abs(p.x)<2.3 ? k : 0.;
}
float lampOn(float z){
  float on = step(uP0.x, z) * (1.-uP0.y);
  if (uP0.w>0.) on *= step(.35, hash1(floor(uT*14.)+z));
  return on;
}
vec2 car(vec3 p, float id){
  vec2 r = vec2(sdRBox(p-vec3(0,.45,0), vec3(.85,.32,1.9), .12), M_CAR);
  r = U(r, vec2(sdRBox(p-vec3(0,.95,-.15), vec3(.75,.25,1.), .14), M_GLASS));
  return r;
}
vec2 map(vec3 p){
  float fl = p.y + ramp(p);
  vec2 r = vec2(fl, M_FLOOR);
  r = U(r, vec2(2.8 - p.y, M_CEIL));
  r = U(r, vec2(10.6 - abs(p.x), M_WALL));
  r = U(r, vec2(p.z + 22., M_WALL));
  // pilares
  vec3 q = p; q.x = abs(q.x); q.x = (q.x<5.6) ? q.x-2.6 : q.x-8.6; q.z = mod(q.z+2.5,5.)-2.5;
  if (p.z<12.) r = U(r, vec2(sdBox(q-vec3(0,1.4,0), vec3(.3,1.4,.3)), M_COL));
  // coches aparcados (bandas a ambos lados)
  vec3 c = p; c.x = abs(c.x)-5.6; float idc = floor(p.z/2.6)+sign(p.x)*7.; c.z = mod(p.z,2.6)-1.3;
  if (hash1(idc*1.7)<.55 && p.z<11. && p.z>-20.) { c.xz = c.zx; r = U(r, car(c, idc)); }
  // tiras fluorescentes
  vec3 l = p; l.x = abs(l.x); l.x = l.x<2.5 ? l.x : l.x-5.6; l.z = mod(p.z,2.5)-1.25;
  float zl = floor(p.z/2.5)*2.5+1.25;
  float strip = sdBox(l-vec3(0,2.74,0), vec3(.07,.04,.6));
  if (p.z<12.) r = U(r, vec2(strip, lampOn(zl)>.5 ? M_LAMP : M_LAMPOFF));
  // salida de emergencia al fondo (escalera)
  r = U(r, vec2(sdBox(p-vec3(-4.,2.35,-21.9), vec3(.45,.14,.05)), M_EXIT));
  r = U(r, vec2(sdBox(p-vec3(-4.,1.05,-21.95), vec3(.6,1.05,.06)), M_SPK));
  // altavoz de megafonía en el pilar (2.6, 0)
  vec3 s = p-vec3(2.6,2.35,.35); r = U(r, vec2(max(sdCylY(s.xzy, .16-.06*(s.y*0.), .12), -sdCylY((s-vec3(0,0,.06)).xzy,.12,.1)), M_SPK));
  // gente (12): de pie o tumbada
  if (uP2.w>.5 && abs(p.x)<6. && p.z>-8.5 && p.z<2.5 || uP2.w>.5 && abs(p.x+4.1)<1. && abs(p.z+3.9)<1.){
    for (int i=ZERO;i<10;i++){
      float fi = float(i); vec2 pos = vec2(-3.5+mod(fi,5.)*1.8+hash1(fi)*.6, -6.+floor(fi/5.)*4.5+hash1(fi*3.)*1.5);
      if (length(pos-uP2.xy)<.8) continue;
      vec3 qf = p-vec3(pos.x,0,pos.y); qf.xz = rot(hash1(fi*5.)*6.28)*qf.xz;
      float lying = 1.-uP1.x;
      float col = mod(fi,3.)<1. ? M_C1 : mod(fi,3.)<2. ? M_C2 : M_C3;
      r = U(r, fig(qf, vec4(0,0,lying,0), 0., col, M_JEANS, mod(fi,4.)+ (mod(fi,4.)>2.5? 4.:0.)));
    }
    // hombre del traje junto a su coche, buscando las llaves
    if (uP1.y>.5){ vec3 qm = p-vec3(-4.1,0,-3.9); qm.xz = rot(1.57)*qm.xz;
      r = U(r, fig(qm, vec4(0,.7+.15*sin(uT*5.),0,0), 0., M_SUIT, M_SUIT, 3.)); }
  }
  // Iris (sudadera roja, pelo largo)
  vec3 qi = p-vec3(uP2.x,0.,uP2.y); qi.y += ramp(vec3(uP2.x,0.,uP2.y));
  qi.xz = rot(uP1.z<0. ? PI : 0.)*qi.xz;
  r = U(r, fig(qi, vec4(0,uP1.w,0,abs(uP1.z)), uT*9., M_HOOD, M_JEANS, 6.+10.*floor(uP2.z+.5)));
  if (uP1.w>.5) r = U(r, vec2(sdBox(qi-vec3(.12,1.36,.74), vec3(.05,.09,.01)), M_PHONE));
  return r;
}
// número de planta en 7 segmentos ("-4", "-3")
float seg(vec2 uv, int d){
  // segmentos a b c d e f g
  int m = d==0?119: d==1?36: d==2?93: d==3?109: d==4?46: d==5?107: d==6?123: d==7?37: d==8?127: d==9?111: 8; // 8 = solo g
  float w = .07; float on = 0.;
  if ((m&1)!=0 && abs(uv.y-.5)<w && abs(uv.x)<.25) on=1.;
  if ((m&2)!=0 && abs(uv.x+.25)<w && uv.y>0. && uv.y<.5) on=1.;
  if ((m&4)!=0 && abs(uv.x-.25)<w && uv.y>0. && uv.y<.5) on=1.;
  if ((m&8)!=0 && abs(uv.y)<w && abs(uv.x)<.25) on=1.;
  if ((m&16)!=0 && abs(uv.x+.25)<w && uv.y<0. && uv.y>-.5) on=1.;
  if ((m&32)!=0 && abs(uv.x-.25)<w && uv.y<0. && uv.y>-.5) on=1.;
  if ((m&64)!=0 && abs(uv.y+.5)<w && abs(uv.x)<.25) on=1.;
  return on;
}
vec3 albedo(float m, vec3 p, vec3 n){
  if (m==M_LAMP) return vec3(2.2,2.5,2.6);
  if (m==M_EXIT) return vec3(.2,2.,.6);
  if (m==M_PHONE) return vec3(1.6,1.8,2.2);
  if (m==M_LAMPOFF) return vec3(.15);
  if (m==M_FLOOR){ vec3 c = vec3(.32,.34,.36)*(.85+.15*noise(p.xz*1.5));
    // líneas de plazas
    float ax = abs(p.x); if (ax>2.6 && ax<8.6 && abs(mod(p.z,2.6)-1.3)>1.24) c = vec3(.8,.8,.75);
    if (ax<.06 && mod(p.z,3.)<1.5) c = vec3(.85,.7,.2);
    return c; }
  if (m==M_COL){ vec3 c = vec3(.55,.57,.58);
    if (p.y<.6) c = mix(c, vec3(.75,.6,.1), step(.5,fract((p.y+p.x+p.z)*2.)));
    // número de planta en las caras que miran al carril
    float ax = abs(p.x); if (abs(n.x)>.5){ float zc = (floor((p.z+2.5)/5.))*5.; vec2 uv = vec2((p.z-zc)*sign(p.x), p.y-1.7)/.32;
      int lvl = int(uP0.z+.5); if (abs(uv.y)<.62 && abs(uv.x+.35)<.3 ){ if (seg(uv+vec2(.35,0.),-1)>.5) c=vec3(.08,.2,.55); }
      if (seg(uv-vec2(.3,0.),lvl)>.5) c=vec3(.08,.2,.55); }
    return c; }
  if (m==M_CEIL) return vec3(.3,.31,.33);
  if (m==M_WALL) return vec3(.38,.4,.42);
  if (m==M_CAR){ float id = floor(p.z/2.6)+sign(p.x)*7.; float h = hash1(id*3.3);
    return h<.25?vec3(.55,.56,.58): h<.5?vec3(.18,.22,.32): h<.75?vec3(.5,.12,.1):vec3(.85,.85,.82); }
  if (m==M_GLASS) return vec3(.05,.07,.1);
  if (m==M_HOOD) return vec3(.75,.1,.1);
  if (m==M_SUIT) return vec3(.1,.11,.14);
  if (m==M_JEANS) return vec3(.18,.24,.38);
  if (m==M_C1) return vec3(.85,.7,.2);
  if (m==M_C2) return vec3(.3,.5,.45);
  if (m==M_C3) return vec3(.55,.55,.6);
  if (m==M_SPK) return vec3(.15,.16,.17);
  if (m==M_SHOE) return vec3(.12);
  if (m==M_SKIN) return vec3(.88,.7,.58);
  if (m==M_HEAD) return headCol(vec3(.88,.7,.58));
  return vec3(.5);
}
float reflectivity(float m){ return 0.; }
vec3 sky(vec3 rd){ return vec3(.01,.015,.03); }
vec4 fogp(){ return vec4(.01,.015,.035, .07); }
vec3 light(vec3 p, vec3 n, vec3 rd, vec3 alb, float m){
  vec3 col = alb*vec3(.035,.05,.09) + alb*vec3(.22,.03,.03)*uP0.y*(1.+.3*sin(uT*3.));
  // tiras más cercanas (rejilla 3 columnas x 2 filas)
  float zb = floor(p.z/2.5)*2.5+1.25;
  for (int j=ZERO-1;j<=1;j++) for (int i=ZERO-1;i<=1;i++){
    float zl = zb + float(j)*2.5; if (zl>12.) continue;
    float on = lampOn(zl); if (on<.5) continue;
    vec3 lp = vec3(float(i)*5.6, 2.6, zl);
    vec3 ld = lp-p; float d = length(ld); ld/=d;
    float dif = max(dot(n,ld),0.);
    if (dif<=0.) continue;
    float sh = (i==0 || abs(p.x-lp.x)<3.) && j==0 ? softShadow(p+n*.02, ld, .03, d-.15) : 1.;
    col += alb*vec3(.85,.95,1.)*dif*sh*2.2/(1.+d*d*.45);
  }
  // salida de emergencia verde
  vec3 le = vec3(-4.,2.2,-21.5)-p; float de = length(le); col += alb*vec3(.1,.8,.3)*max(dot(n,le/de),0.)*1.5/(1.+de*de*.5);
  // pantalla del móvil sobre la cara de Iris
  if (uP1.w>.5){ vec3 lph = vec3(uP2.x+.12,1.4,uP2.y+.6)-p; float dp = length(lph); col += alb*vec3(.6,.75,1.)*max(dot(n,lph/dp),0.)*.5/(1.+dp*dp*8.); }
  return col;
}
