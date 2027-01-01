// The logo ending, drawn frame by frame. node ending.js <out dir>
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{execSync}=require('child_process');
const C=JSON.parse(execSync(`python3 -c "import clock,json;a,b=clock.span('tag');print(json.dumps([a,b,[w[2] for w in clock.WORDS]]))"`,{cwd:__dirname})); const [a,b,[T1,T2,T3]]=C; const out=process.argv[2]; fs.mkdirSync(out,{recursive:true});
const svg=fs.readFileSync(__dirname+'/../../../logo/final/motorpal-logo-dark.svg','utf8').replace(/<\?xml.*?\?>/,'').replace(/<rect id="background"[^>]*\/>/,''); const font=w=>'data:font/ttf;base64,'+fs.readFileSync(`${__dirname}/../../dashboard-lights-part-2/assets/fonts/plus-jakarta-sans/PlusJakartaSans-${w}.ttf`).toString('base64');
const html=`<style>@font-face{font-family:'Plus Jakarta Sans';font-weight:700;src:url(${font('Bold')})}@font-face{font-family:PJ;font-weight:500;src:url(${font('Medium')})}@font-face{font-family:PJ;font-weight:800;src:url(${font('ExtraBold')})}
body{margin:0;width:1080px;height:1920px;overflow:hidden;background:radial-gradient(900px 760px at 50% 41%,#0d2b1f 0%,#0A0F0D 60%,#0A0A0A 100%)}#l{position:absolute;left:${540-1150*.78/2-40*.78}px;top:640px}#l svg{width:${1360*.78}px;height:${400*.78}px;overflow:visible}
#t{position:absolute;top:985px;width:1080px;text-align:center;font:500 54px PJ;color:#fff;white-space:pre}#t span{display:inline-block}#t .g{font-weight:800;color:#00C47F}</style><div id=l>${svg}</div><div id=t><span>Know</span> <span>your</span> <span>vehicle</span> <span class=g>better.</span></div>`;
(async()=>{const br=await chromium.launch(),p=await br.newPage({viewport:{width:1080,height:1920}});await p.setContent(html);await p.evaluate(()=>document.fonts.ready);
 const wd=await p.evaluate(()=>{const s=document.querySelector('#l svg'),i=s.querySelector('#icon'),n=s.querySelector('#name'),k=s.getBoundingClientRect().width/1360,bi=i.getBBox(),bn=n.getBBox();window.I=i;window.N=n;window.base=i.getAttribute('transform');
  // centre the artwork as it really measures
  const L=s.getBoundingClientRect().left,x0=i.getBoundingClientRect().left,x1=n.getBoundingClientRect().right;document.querySelector('#l').style.left=(L+540-(x0+x1)/2)+'px';window.K=k;const ir=i.getBoundingClientRect();window.DX=(540-(ir.left+ir.right)/2)/k;
  const d=document.createElementNS('http://www.w3.org/2000/svg','clipPath');d.id='cp';d.innerHTML='<rect id=cr x=0 y=-100 width=2000 height=700 />';s.prepend(d);const g=document.createElementNS('http://www.w3.org/2000/svg','g');g.setAttribute('clip-path','url(#cp)');n.parentNode.insertBefore(g,n);g.append(n);window.EDGE=(ir.right-L)/k+14;return [x0,x1]});
 const N=Math.round((b-a)*30)+2;
 for(let f=0;f<N;f++){const t=a+f/30;await p.evaluate(([t,a,T1,T2,T3])=>{const c=x=>Math.min(1,Math.max(0,x)),o=x=>1-(1-c(x))**4,io=x=>{x=c(x);return x<.5?4*x**3:1-(2-2*x)**3/2},bk=x=>{x=c(x);return 1+2.1*(x-1)**3+1.1*(x-1)**2};
  const m=io((t-T1+.12)/.55);I.setAttribute('transform',`translate(${DX*(1-m)} 0) `+base);
  I.querySelectorAll('#dial path').forEach((q,i)=>{const k=o((t-a-.2-.06*i)/.45);q.style.opacity=k;q.setAttribute('transform',`rotate(${-50*(1-k)} 256 282)`)});
  const h=bk((t-a-.3)/.6);I.querySelector('#needle').style.opacity=c((t-a-.3)/.12);I.querySelector('#needle').setAttribute('transform',`rotate(${-150*(1-h)} 256 282)`);I.querySelector('#hub').style.opacity=c((t-a-.25)/.15);
  const r=o((t-T1)/.7);N.setAttribute('transform',`translate(${-420*(1-r)} 0)`);N.style.opacity=c((t-T1)/.1);document.querySelector('#cr').setAttribute('x',EDGE+DX*(1-m));
  const W=[T2,T2+.28,T2+.52,T3];document.querySelectorAll('#t span').forEach((s,i)=>{const k=o((t-W[i]+.05)/.4);s.style.opacity=k;s.style.transform=`translateY(${18*(1-k)}px)`})},[t,a,T1,T2,T3]);
  await p.screenshot({path:`${out}/${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:95})}
 console.log(N,wd);await br.close()})();
