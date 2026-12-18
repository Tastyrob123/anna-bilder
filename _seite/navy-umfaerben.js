(function(){
function hsl(r,g,b){r/=255;g/=255;b/=255;const M=Math.max(r,g,b),m=Math.min(r,g,b);let h=0,s=0,l=(M+m)/2;if(M!==m){const d=M-m;s=l>.5?d/(2-M-m):d/(M+m);h=M===r?(g-b)/d+(g<b?6:0):M===g?(b-r)/d+2:(r-g)/d+4;h*=60}return[h,s,l]}
function rgb(h,s,l){h/=360;const f=(p,q,t)=>{if(t<0)t+=1;if(t>1)t-=1;return t<1/6?p+(q-p)*6*t:t<1/2?q:t<2/3?p+(q-p)*(2/3-t)*6:p};if(!s)return[l,l,l].map(v=>Math.round(v*255));const q=l<.5?l*(1+s):l+s-l*s,p=2*l-q;return[f(p,q,h+1/3),f(p,q,h),f(p,q,h-1/3)].map(v=>Math.round(v*255))}
function neu(r,g,b){const[h,s,l]=hsl(r,g,b);if(l>=.36&&!(l<.46&&(h<14||h>=320)&&s>.3))return null;if(!(h<=95||h>=320||s<.16))return null;if(l<.02)return null;return rgb(235,.31,l)}
function farbe(t){
 return t.replace(/#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b/g,(a,x)=>{if(x.length<5)x=x.split('').map(c=>c+c).join('');const r=parseInt(x.slice(0,2),16),g=parseInt(x.slice(2,4),16),b=parseInt(x.slice(4,6),16),al=x.length===8?x.slice(6):'';const n=neu(r,g,b);return n?'#'+n.map(v=>v.toString(16).padStart(2,'0')).join('')+al:a})
  .replace(/rgba?\(\s*(\d+(?:\.\d+)?)[\s,]+(\d+(?:\.\d+)?)[\s,]+(\d+(?:\.\d+)?)\s*(?:[,\/]\s*([\d.]+%?))?\s*\)/g,(a,r,g,b,al)=>{const n=neu(+r,+g,+b);return n?(al!==undefined?`rgba(${n[0]}, ${n[1]}, ${n[2]}, ${al})`:`rgb(${n[0]}, ${n[1]}, ${n[2]})`):a});
}
function stil(st){for(let i=0;i<st.length;i++){const p=st[i],v=st.getPropertyValue(p);if(!v)continue;const U=[];const w0=v.replace(/url\((['"])(?:(?!\1).)*\1\)|url\([^)]*\)/g,m=>{U.push(m);return '\u0001'+(U.length-1)+'\u0001'});const w=farbe(w0).replace(/\u0001(\d+)\u0001/g,(m,i)=>U[+i]);if(w!==v)st.setProperty(p,w,st.getPropertyPriority(p))}}
function regeln(rs){for(const r of rs){if(r.style)stil(r.style);if(r.cssRules)regeln(r.cssRules)}}
window.__navy=function(){for(const s of document.styleSheets){try{regeln(s.cssRules)}catch(e){}}const m=document.querySelector('meta[name=theme-color]');if(m)m.content=farbe(m.content)};
})();