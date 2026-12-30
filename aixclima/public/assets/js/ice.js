/* Eisberg-Szene: ein Fullscreen-Quad, zwei gerenderte Bilder (über/unter Wasser), alles andere im Shader. */
(function () {
  'use strict';
  const VS = 'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
  const FS = `precision highp float;
varying vec2 v;
uniform sampler2D tA,tU,tM,tD,tF,tI;
uniform vec4 uView;      /* cx, oben, breite, hoehe (Welt) */
uniform vec4 uDig;       /* x-mitte, basis, breite, sichtbar */
uniform vec2 uMouse;
uniform float uT,uTemp,uWarm,uCold,uAspect,uSnow,uDepth;
const float HOR=.225;
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float cell(float t,vec2 q){vec2 c=vec2(mod(t,4.),floor(t/4.));return texture2D(tD,(c+clamp(q,.004,.996))/vec2(4.,5.)).r;}
float digit(vec2 q){if(q.x<0.||q.x>1.||q.y<0.||q.y>1.)return 0.;float t=clamp(uTemp-16.,0.,19.);float a=floor(t),f=smoothstep(.25,.75,t-a);return mix(cell(a,q),cell(min(a+1.,19.),q),f);}
vec2 dq(vec2 w){float dh=uDig.z*.5;return vec2((w.x-uDig.x)/uDig.z+.5,1.-(w.y-uDig.y+dh*.222)/dh);}
vec3 sky(vec2 w){return texture2D(tA,vec2((w.x+2.8)/5.6,(3.35-w.y)/3.8)).rgb;}
vec3 stoff(vec2 w){return texture2D(tI,w*vec2(.46,.46)+vec2(.13,.07)).rgb;}
/* Ziffern als Eisblock: Vorderseite mit Gletscherstruktur, rechte Flanke im Schatten */
vec4 ice(vec2 w,float soft){
  vec3 st=stoff(w);float k=dot(st,vec3(.33));float zack=(k-.62)*.030+(n2(w*31.)-.5)*.010;
  float px=.020*soft;vec2 q=dq(w);float s=digit(q)+zack;float a=smoothstep(.5-px,.5+px,s);
  float side=0.;float tief=1.;for(int i=1;i<=7;i++){float f=float(i)/7.;float e=digit(dq(w-vec2(.140,-.004)*f))+zack;float m=smoothstep(.5-px,.5+px,e);if(m>side){side=m;tief=min(tief,f);}}
  float al=max(a,side);if(al<=0.)return vec4(0.);
  vec2 e=vec2(.0065,.013);vec2 g=vec2(digit(q+vec2(e.x,0.))-digit(q-vec2(e.x,0.)),-(digit(q+vec2(0.,e.y))-digit(q-vec2(0.,e.y))));
  float in_=clamp((s-.5)*4.5,0.,1.);float fase=1.-smoothstep(.16,.42,in_+(k-.6)*.5);vec2 n=-g*fase*15.;
  float licht=dot(n,normalize(vec2(-.86,.50)));
  float lee=smoothstep(.35,.75,n2(w*vec2(1.9,1.1)+7.)+.35*(k-.5));
  vec3 front=mix(st*vec3(1.10,1.06,1.02)+.055,st*vec3(.72,.89,.99)+vec3(.02,.04,.05),lee*.55);
  front=mix(front,vec3(.985,.975,.955),clamp(licht,0.,1.)*.80);front=mix(front,st*vec3(.34,.62,.83),clamp(-licht,0.,1.)*.88);
  float hoch=(w.y-uDig.y)/(uDig.z*.30);front*=mix(vec3(.80,.92,.98),vec3(1.),smoothstep(.0,.45,hoch));
  vec3 flanke=stoff(w*vec2(2.6,1.)+.4)*vec3(.27,.55,.78)*(1.10-.38*tief);
  vec3 c=mix(flanke,front,a);
  c=mix(c,vec3(.72,.82,.90),.10);
  c=mix(c,c*vec3(.38,.66,.78),smoothstep(.075,.0,w.y-uDig.y-.012*sin(w.x*21.)));
  return vec4(c,al);
}
float snow(vec2 u,float t){float s=0.;for(int i=0;i<4;i++){float k=float(i);float z=7.+k*6.5;vec2 p=u*z;p.x+=t*(.55+.22*k)*(1.+1.6*uCold)+sin(t*.4+k*2.+u.y*3.)*.4;p.y+=t*(1.+.25*k);vec2 id=floor(p);vec2 f=fract(p)-.5;float r=h1(id+k*17.);vec2 o=vec2(h1(id+3.1),h1(id+7.7))-.5;float d=length(f-o*.7);float sz=.035+.05*r;s+=smoothstep(sz,sz*.25,d)*step(.66-.22*uCold,r)*(1.-.17*k);}return s;}
void main(){
  vec2 w=vec2(uView.x+(v.x-.5)*uView.z,uView.y-(1.-v.y)*uView.w);
  float wl=-.235+.020*sin(w.x*2.7+uT*.8)+.011*sin(w.x*6.1-uT*1.25)+.007*sin(w.x*13.+uT*2.1);
  float px=uView.w/900.;vec3 col;
  float ab=smoothstep(-1.2*px,1.2*px,w.y-wl);
  vec3 cA=vec3(0.),cU=vec3(0.);
  if(ab>0.){
    vec2 uv=vec2((w.x+2.8)/5.6,(3.35-w.y)/3.8);
    vec4 m0=texture2D(tM,uv);
    uv+=uMouse*vec2(.0065,.0035)*(m0.g-.35);
    float up=max(w.y-HOR,0.);
    uv.x+=(sin(w.y*75.-uT*7.+n2(w*5.+uT)*5.)+sin(w.y*41.-uT*4.3))*.00085*uWarm*exp(-up*1.1);
    vec4 m=texture2D(tM,uv);float dn=max(HOR-w.y,0.);
    float wat=m.b*step(w.y,HOR);
    vec2 rp=vec2(w.x*9./(.10+dn*2.2),1.1/(dn+.018));
    float rip=(n2(vec2(rp.x*.55,rp.y*2.2-uT*.9))-.5)+(n2(vec2(rp.x*1.2+4.,rp.y*4.-uT*1.6))-.5)*.6;
    uv+=vec2(rip*.0065,rip*.0042)*wat*smoothstep(0.,.06,dn);
    cA=texture2D(tA,uv).rgb;
    if(uDig.w>0.){
      vec4 d=ice(w-uMouse*vec2(.012,.004),1.);float back=(1.-m.r)*smoothstep(-.004,.004,w.y-uDig.y-.006*sin(w.x*17.+uT*1.3));
      cA=mix(cA,d.rgb,d.a*back*uDig.w);
      float tr=uDig.y-w.y;if(tr>0.&&uDig.y<.3){vec2 rf=vec2(w.x+rip*(.05+tr*.35),uDig.y+tr*1.25+rip*.05);vec4 r=ice(rf,3.+tr*22.);cA=mix(cA,r.rgb*vec3(.66,.80,.90),r.a*.62*smoothstep(.46,.0,tr)*(1.-m.r));cA=mix(cA,vec3(.86,.93,.97),smoothstep(.012,.0,abs(tr-.004))*d.a*0.);}
    }
    /* Hitze */
    float l=dot(cA,vec3(.3,.59,.11));vec3 hot=mix(cA,vec3(l),.18)*vec3(1.17,.94,.70)+vec3(.20,.095,.015)*exp(-abs(w.y-HOR)*1.25)+vec3(.07,.02,-.02);
    cA=mix(cA,hot,uWarm);
    /* Kaelte */
    vec3 kalt=mix(vec3(l),cA,.80)*vec3(.95,1.02,1.07)+vec3(.02,.035,.05);cA=mix(cA,kalt,uCold*.85);
    cA=mix(cA,vec3(.90,.95,.98),uCold*.22*exp(-abs(w.y-HOR)*1.0));
    float k=smoothstep(.030,.0,w.y-wl);cA=mix(cA,cA*vec3(.35,.62,.72),k*.75);
  }
  if(ab<1.){
    float d=wl-w.y;vec2 q=w;
    q.x+=(n2(vec2(w.x*2.4+uT*.16,w.y*2.1-uT*.12))-.5)*.030*(1.+1.2*exp(-d*3.));q.y+=(n2(vec2(w.x*2.1-uT*.13,w.y*2.6+uT*.1))-.5)*.022;
    vec2 uv=vec2((q.x+2.8)/5.6,(.18-q.y)/4.4);uv.x+=uMouse.x*.004;cU=texture2D(tU,clamp(uv,.001,.999)).rgb;
    float a=(w.x+1.9)/(1.+.30*(d+.6));float ray=n2(vec2(a*2.6+uT*.05,uT*.07))*n2(vec2(a*7.5-uT*.09,3.+uT*.05));
    ray=smoothstep(.20,.75,ray);cU+=vec3(.10,.24,.28)*ray*exp(-d*.75)*smoothstep(0.,.5,d);
    float lu=dot(cU,vec3(.3,.59,.11));vec2 cp=mod(q*3.1,6.2832)-250.,ci=cp;float cc=1.;for(int i=0;i<4;i++){float t=uT*.32*(1.-(3.5/float(i+1)))+23.;ci=cp+vec2(cos(t-ci.x)+sin(t+ci.y),sin(t-ci.y)+cos(t+ci.x));cc+=1./length(vec2(cp.x/(sin(ci.x+t)/.0052),cp.y/(cos(ci.y+t)/.0052)));}
    cc=pow(abs(1.17-pow(cc/4.,1.4)),8.);cU+=vec3(.34,.52,.52)*clamp(cc,0.,1.)*exp(-d*1.05)*smoothstep(.30,.60,lu)*.80;
    cU+=vec3(.42,.70,.74)*(exp(-d*34.)*.42+exp(-d*6.)*.07);
    vec2 bu=vec2(w.x*7.,(w.y-uT*.16)*7.);vec2 bi=floor(bu);vec2 bf=fract(bu)-.5;float br=h1(bi);vec2 bo=vec2(h1(bi+5.)-.5,h1(bi+9.)-.5)*.6;bo.x+=sin(uT*1.4+br*9.)*.08;float bd=length(bf-bo);float bs=.02+.05*br;
    cU+=vec3(.7,.95,1.)*step(.90,br)*(smoothstep(bs,bs*.8,bd)-.75*smoothstep(bs*.8,bs*.5,bd))*.55*exp(-d*.35);
    cU*=1.-.30*smoothstep(.55,-1.3,w.x-uView.x)*smoothstep(-.1,.5,d)*step(1.,uAspect);cU*=1.-.36*step(uAspect,1.)*smoothstep(-.10,.50,d);cU=mix(cU,cU*vec3(1.12,.98,.88),uWarm*.4*exp(-d*1.));
  }
  col=mix(cU,cA,ab);
  if(uSnow>0.&&ab>0.)col=mix(col,vec3(1.),clamp(snow(vec2(v.x*uAspect,v.y),uT*.55),0.,1.)*uSnow*ab*.85);
  /* Frost waechst vom Rand */
  vec2 fuv=v;float fr=texture2D(tF,fuv).r;float ed=min(min(v.x,1.-v.x)*uAspect,min(v.y,1.-v.y))*1.;
  float grow=uCold*.44-.02;float ff=smoothstep(grow+.02,grow-.10,ed*1.15+fr*.34)*(1.-uWarm)*ab;
  float rel=texture2D(tF,fuv*1.7).g;col=mix(col,mix(vec3(.80,.90,.96),vec3(1.),rel),ff*(.42+.40*rel));
  col*=1.-.16*pow(length((v-.5)*vec2(1.,.8))*1.25,3.);
  col+=(h1(gl_FragCoord.xy+fract(uT))-.5)/220.;
  gl_FragColor=vec4(col,1.);
}`;

  function start(canvas, opt) {
    const gl = canvas.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: !!opt.keep, failIfMajorPerformanceCaveat: !opt.immer });
    if (!gl) return null;
    // Ohne Grafikchip rechnet der Prozessor jedes Bild: dann lieber die fertigen Bilder zeigen
    const info = gl.getExtension('WEBGL_debug_renderer_info'), chip = info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : '';
    if (!opt.immer && /swiftshader|llvmpipe|software|basic render/i.test(chip)) return null;
    const mk = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
    const pr = gl.createProgram();
    try { gl.attachShader(pr, mk(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, mk(gl.FRAGMENT_SHADER, FS)); } catch (e) { console.warn(e); return null; }
    gl.linkProgram(pr); gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, 'p'); const loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    const U = {}; ['uView', 'uDig', 'uMouse', 'uT', 'uTemp', 'uWarm', 'uCold', 'uAspect', 'uSnow', 'uDepth', 'tA', 'tU', 'tM', 'tD', 'tF', 'tI'].forEach(n => U[n] = gl.getUniformLocation(pr, n));
    const max = gl.getParameter(gl.MAX_TEXTURE_SIZE);
    const load = (src, unit, name, kachel) => new Promise((ok, no) => {
      const im = new Image(); im.decoding = 'async';
      im.onload = () => {
        const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t);
        gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
        let s = im; if (im.width > max) { s = document.createElement('canvas'); s.width = max; s.height = Math.round(im.height * max / im.width); s.getContext('2d').drawImage(im, 0, 0, s.width, s.height); }
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, s);
        const r = kachel ? gl.MIRRORED_REPEAT : gl.CLAMP_TO_EDGE; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, r); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, r);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.uniform1i(U[name], unit); ok();
      }; im.onerror = no; im.src = src;
    });
    const S = { temp: 34, scroll: 0, mx: 0, my: 0, on: true, t: 0 };
    let tm = [0, 0], w = 0, h = 0, last = 0, raf = 0, cur = 0, cost = 0, frames = 0, scale = 1;
    function size() { const r = canvas.getBoundingClientRect(); const d = Math.min(window.devicePixelRatio || 1, opt.dpr || 1.6) * scale; w = Math.max(2, Math.round(r.width * d)); h = Math.max(2, Math.round(r.height * d)); if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; } }
    function view() {
      const a = w / h, wide = Math.min(1, Math.max(0, (a - .6) / .75)), p = 1 - Math.pow(1 - cur, 2.1), v0 = Math.min(4.55, 5.46 / a);
      const z = p * p * (3 - 2 * p), vh = v0 + (Math.min(v0, 3.3) - v0) * z * (1 - wide), vw = vh * a; /* hochkant: beim Tauchen naeher heran */
      const lim = 2.79 - vw / 2, cx = Math.max(-lim, Math.min(lim, (-.16 + (.50 + .16) * Math.min(1, p * 1.4)) * (1 - wide)));
      const o0 = Math.min(3.33, v0 - .11);
      return { a, vh, vw, cx, wide, top: o0 + (-4.18 + vh - o0) * p };
    }
    function draw() {
      const V = view(), T = S.temp, v0 = Math.min(4.55, 5.46 / V.a) * V.a;
      gl.viewport(0, 0, w, h);
      gl.uniform4f(U.uView, V.cx, V.top, V.vw, V.vh);
      const dw = V.wide > .5 ? 4.62 : Math.min(4.6, v0 * .98), dx = V.wide > .5 ? -.62 : -.19, by = V.wide > .5 ? .085 : .44;
      gl.uniform4f(U.uDig, dx, by, dw, 1);
      gl.uniform2f(U.uMouse, tm[0], tm[1]); gl.uniform1f(U.uT, S.t); gl.uniform1f(U.uTemp, T);
      gl.uniform1f(U.uWarm, Math.max(0, Math.min(1, (T - 21.5) / 11))); gl.uniform1f(U.uCold, Math.max(0, Math.min(1, (21 - T) / 5)));
      gl.uniform1f(U.uAspect, V.a); gl.uniform1f(U.uSnow, Math.max(0, Math.min(1, (25 - T) / 5)) * (opt.still ? 0 : 1)); gl.uniform1f(U.uDepth, cur);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    function loop(now) {
      raf = requestAnimationFrame(loop); if (!S.on) { last = now; return; }
      const dt = Math.min(.05, (now - last) / 1000 || .016); 
      /* zu langsame Geraete: Aufloesung schrittweise senken */
      if (last && !document.hidden) { cost += now - last; if (++frames === 45) { if (cost / 45 > 26 && scale > .5) { scale *= .8; size(); } cost = 0; frames = 0; } }
      last = now; S.t += dt; cur += (S.scroll - cur) * Math.min(1, dt * 9); tm[0] += (S.mx - tm[0]) * dt * 3; tm[1] += (S.my - tm[1]) * dt * 3; draw();
    }
    size(); addEventListener('resize', () => { size(); if (opt.still) draw(); });
    S.ready = Promise.all([load(opt.above, 0, 'tA'), load(opt.under, 1, 'tU'), load(opt.mask, 2, 'tM'), load(opt.digits, 3, 'tD'), load(opt.frost, 4, 'tF', true), load(opt.stoff, 5, 'tI', true)]).then(() => { gl.getError(); cur = S.scroll; if (opt.still) draw(); else raf = requestAnimationFrame(loop); });
    S.draw = () => { cur = S.scroll; draw(); }; S.size = size;
    canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); cancelAnimationFrame(raf); canvas.style.opacity = 0; });
    return S;
  }
  window.AixEis = { start };
})();
