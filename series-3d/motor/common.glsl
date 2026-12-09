// ---------- biblioteca común (primitivas, personaje, raymarch) ----------
#define PI 3.14159265
#define ZERO (min(int(uT),0))
float gHD; vec3 gHead; float gHair; float gRefl = 0.; float gFace;
vec2 map(vec3 p); vec3 albedo(float m, vec3 p, vec3 n); vec3 light(vec3 p, vec3 n, vec3 rd, vec3 alb, float m);
vec3 sky(vec3 rd); vec4 fogp(); float reflectivity(float m);
mat2 rot(float a){ float c=cos(a), s=sin(a); return mat2(c,-s,s,c); }
float hash1(float n){ return fract(sin(n)*43758.5453); }
float hash2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(hash2(i),hash2(i+vec2(1,0)),f.x), mix(hash2(i+vec2(0,1)),hash2(i+vec2(1,1)),f.x), f.y); }
float sdBox(vec3 p, vec3 b){ vec3 q=abs(p)-b; return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.); }
float sdRBox(vec3 p, vec3 b, float r){ return sdBox(p,b-r)-r; }
float sdCap(vec3 p, vec3 a, vec3 b, float r){ vec3 pa=p-a, ba=b-a; float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.); return length(pa-ba*h)-r; }
float sdCylY(vec3 p, float r, float h){ vec2 d=abs(vec2(length(p.xz),p.y))-vec2(r,h); return min(max(d.x,d.y),0.)+length(max(d,0.)); }
float sdSph(vec3 p, float r){ return length(p)-r; }
// prisma triangular (tejado) a lo largo de z
float sdRoof(vec3 p, float w, float h, float l){ vec3 q=abs(p); float ln=sqrt(w*w+h*h); return max(q.z-l, max((q.x*h+p.y*w-w*h)/ln, -p.y)); }
vec2 U(vec2 a, vec2 b){ return a.x<b.x ? a : b; }

#define M_SKIN 1.
#define M_HEAD 2.
#define M_SHOE 3.
#define M_BLOOD 4.

// Personaje low poly. p en espacio local (pies en y=0, mira hacia +z).
// pose: x=bailar, y=brazo derecho al frente, z=tumbado, w=andar/correr. ph = fase de animación.
// cT, cB = material de arriba y de abajo. hair = color de pelo (0 oscuro, 1 castaño, 2 rubio, 3 canoso, 4 calvo)
vec2 fig(vec3 p, vec4 pose, float ph, float cT, float cB, float hair){
  if (pose.z>0.){ p.y -= .18*pose.z; p.yz = rot(-1.45*pose.z)*p.yz; p.y += .0; }
  float bb = sdBox(p-vec3(0,1.,0), vec3(.75,1.1,.75)); if (bb>.4) return vec2(bb, 0.);
  float tapL = max(0.,-pose.x); pose.x = max(pose.x,0.);
  float s = sin(ph), c = cos(ph);
  float sway = pose.x*s*.12;
  p.x -= sway*p.y*.5;
  p.y -= pose.x*abs(s)*.07 + pose.w*abs(c)*.04;
  vec2 r = vec2(1e5,0.);
  float lk = pose.x*s*.3 + pose.w*s*.5;
  vec3 hipL=vec3(-.11,.86,0.), hipR=vec3(.11,.86,0.);
  vec3 ftL=vec3(-.13,.07+max(0.,-pose.x*s)*.22+tapL*max(0.,sin(uT*15.))*.2, lk*.55+tapL*.06), ftR=vec3(.13,.07+max(0.,pose.x*s)*.22,-lk*.55);
  vec3 knL=mix(hipL,ftL,.5)+vec3(0,0,.06+abs(lk)*.15), knR=mix(hipR,ftR,.5)+vec3(0,0,.06+abs(lk)*.15);
  float dl = min(min(sdCap(p,hipL,knL,.078), sdCap(p,knL,ftL,.07)), min(sdCap(p,hipR,knR,.078), sdCap(p,knR,ftR,.07)));
  r = U(r, vec2(dl, cB));
  float shL = sdBox(p-ftL-vec3(0,-.025,.05), vec3(.065,.04,.12)), shR = sdBox(p-ftR-vec3(0,-.025,.05), vec3(.065,.04,.12));
  r = U(r, vec2(min(shL,shR), M_SHOE));
  float to = sdRBox(p-vec3(0,1.12,0), vec3(.2,.3,.12), .06);
  if (mod(hair,10.)>4.5 && mod(hair,10.)<5.5){ // falda larga
    vec3 sq = p-vec3(0,.7,0); float rr = mix(.34,.2,clamp((sq.y+.36)/.75,0.,1.));
    float sk = max(length(sq.xz*vec2(1.,1.25))-rr, abs(sq.y)-.36)*.7; r = U(r, vec2(sk, cB)); }
  r = U(r, vec2(to, cT));
  vec3 aL=vec3(-.26,1.36,0.), aR=vec3(.26,1.36,0.);
  vec3 hL = vec3(-.3,.82,.04+pose.w*c*.25), hR = vec3(.3,.82,.04-pose.w*c*.25);
  hL = mix(hL, vec3(-.38,1.86+.12*s,.12), pose.x);
  hR = mix(hR, vec3(.36,1.82-.12*s,.12), pose.x);
  hR = mix(hR, vec3(.12,1.34,.68), pose.y);
  vec3 eL = mix(aL,hL,.5)+vec3(-.04,0,-.03), eR = mix(aR,hR,.5)+vec3(.04,0,-.03);
  float da = min(min(sdCap(p,aL,eL,.068), sdCap(p,eL,hL,.06)), min(sdCap(p,aR,eR,.068), sdCap(p,eR,hR,.06)));
  r = U(r, vec2(da, cT));
  r = U(r, vec2(min(sdSph(p-hL,.07), sdSph(p-hR,.07)), M_SKIN));
  r = U(r, vec2(sdCap(p,vec3(0,1.4,0),vec3(0,1.5,0),.065), M_SKIN));
  vec3 hp = p-vec3(0,1.66,0); hp.xz = rot(pose.x*s*.2)*hp.xz;
  float hd = sdRBox(hp, vec3(.14,.16,.14), .075);
  if (hd < gHD){ gHD = hd; gHead = hp; gHair = mod(hair,10.); gFace = floor(hair/10.); }
  r = U(r, vec2(hd, M_HEAD));
  return r;
}
// color de la cabeza: cara simple (ojos, boca) y pelo
vec3 headCol(vec3 skin){
  vec3 hp = gHead; vec3 col = skin;
  if (gHair>4.5 && gHair<5.5){ // cofia blanca
    if (hp.y>.0 || (hp.z<-.02)) col = vec3(.88,.86,.8); 
  }
  vec3 hc = gHair<.5 ? vec3(.06,.05,.05) : gHair<1.5 ? vec3(.25,.14,.07) : gHair<2.5 ? vec3(.75,.6,.3) : gHair<3.5 ? vec3(.6,.6,.62) : skin;
  bool hairz = gHair<4.5 && ((hp.y>.08 + .03*sin(hp.x*30.)) || (hp.z<-.06 && hp.y>-.12));
  if (gHair>5.5) { hc = gHair<6.5 ? vec3(.07,.05,.05) : vec3(.35,.2,.1); hairz = (hp.y>.06) || (hp.z<-.04) || (abs(hp.x)>.17 && hp.y>-.2); }
  if (hairz) col = hc;
  if (hp.z>.1){
    vec2 e = vec2(abs(hp.x)-.065, hp.y-.02);
    if (length(e*vec2(1.,.8))<.026*(1.-gFace*.0)) col = vec3(.03);
    if (gFace>.5 && length(e*vec2(1.,.8))<.05 && length(e*vec2(1.,.8))>.026) col = vec3(.95); // ojos muy abiertos
    float mw = gFace>1.5 ? .05 : .045;
    if (abs(hp.y+.075)<(gFace>1.5?.028:.009) && abs(hp.x)<mw) col = vec3(.08,.02,.02);
  }
  return col;
}
float softShadow(vec3 ro, vec3 rd, float mint, float maxt);
vec3 calcNormal(vec3 p){ vec3 n=vec3(0.); for(int i=ZERO;i<4;i++){ vec3 e=.5773*(2.*vec3(float(((i+3)>>1)&1),float((i>>1)&1),float(i&1))-1.); n+=e*map(p+e*.0015).x; } return normalize(n); }
float softShadow(vec3 ro, vec3 rd, float mint, float maxt){
  float res=1., t=mint;
  for(int i=ZERO;i<24;i++){ vec2 hh=map(ro+rd*t); float h = hh.y>=100. ? max(hh.x,.05) : hh.x; res=min(res, 8.*h/t); t+=clamp(h,.03,.4); if(res<.02||t>maxt) break; }
  return clamp(res,0.,1.);
}
vec2 march(vec3 ro, vec3 rd, float tmax){
  float t=.02; float m=-1.;
  for(int i=ZERO;i<110;i++){ vec2 h=map(ro+rd*t); if(h.x<.0015*t){ m=h.y; break; } t+=h.x*.92; if(t>tmax) break; }
  return vec2(t,m);
}
vec3 shadeHit(vec3 ro, vec3 rd, vec2 h){
  vec3 p = ro+rd*h.x; gHD=1e5; vec2 mm = map(p); vec3 n = calcNormal(p);
  vec3 alb = albedo(h.y, p, n);
  if (h.y >= 100.) return alb;
  return light(p, n, rd, alb, h.y);
}
vec3 render(vec3 ro, vec3 rd){
  gHD = 1e5; gRefl = 0.;
  vec4 fg = fogp();
  vec2 h = march(ro, rd, 80.);
  vec3 col;
  if (h.y < 0.) col = sky(rd);
  else {
    col = shadeHit(ro, rd, h);
    float rf = reflectivity(h.y);
    if (rf > 0.){
      vec3 p = ro+rd*h.x; vec3 n = calcNormal(p); vec3 r2 = reflect(rd, n);
      gRefl = 1.; vec2 h2 = march(p+n*.01, r2, 30.);
      vec3 c2 = h2.y<0. ? sky(r2) : shadeHit(p+n*.01, r2, h2);
      col = mix(col, c2, rf); gRefl = 0.;
    }
    col = mix(fg.rgb, col, exp(-fg.w*h.x));
  }
  return col;
}
