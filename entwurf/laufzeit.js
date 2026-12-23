// Zeigt die Seiten aus project/ ohne den Entwurf bei Claude. zeige('Main', element) zeichnet eine Seite.
const ORT=new URL('.',document.currentScript.src).href;
class DCLogic{constructor(p){this.props=p}setState(s){Object.assign(this.state,s);this.neu()}forceUpdate(){this.neu()}}
const hol=(p,s)=>p.trim().split('.').reduce((o,k)=>o?.[k],s);
const voll=/^\{\{([^}]+)\}\}$/;
async function lade(n){const roh=(await(await fetch(ORT+'project/'+n+'.dc.html',{cache:'no-cache'})).text()).replaceAll('/_blob/',ORT+'_blob/');const d=new DOMParser().parseFromString(roh,'text/html');return{x:d.querySelector('x-dc'),js:d.querySelector('[data-dc-script]').textContent}}
function bau(k,s,ziel){for(const c of k.childNodes){if(c.nodeType===3){ziel.append(c.data.replace(/\{\{([^}]+)\}\}/g,(_,p)=>hol(p,s)??'??'+p));continue}if(c.nodeType!==1)continue;const t=c.tagName.toLowerCase();
if(t==='helmet'){for(const l of c.querySelectorAll('link'))if(!document.head.querySelector(`[href="${l.getAttribute('href')}"]`))document.head.append(l.cloneNode());continue}
if(t==='sc-if'){if(hol(c.getAttribute('value').match(voll)[1],s))bau(c,s,ziel);continue}
if(t==='sc-for'){hol(c.getAttribute('list').match(voll)[1],s).forEach((v,i)=>bau(c,{...s,[c.getAttribute('as')]:v,$index:i},ziel));continue}
if(t==='dc-import'){const d=document.createElement('div');ziel.append(d);const p={};for(const a of c.attributes)p[a.name]=a.value;stelle(p.name,p,d);continue}
const e=c.cloneNode(false);for(const a of[...c.attributes]){const m=a.value.match(voll);if(/^on/i.test(a.name)){e.removeAttribute(a.name);e.addEventListener(a.name.toLowerCase()==='onchange'?'input':a.name.slice(2).toLowerCase(),hol(m[1],s))}else if(a.value.includes('{{'))e.setAttribute(a.name,a.value.replace(/\{\{([^}]+)\}\}/g,(_,p)=>hol(p,s)))}bau(c,s,e);ziel.append(e)}}
async function stelle(n,p,ziel){const{x,js}=await lade(n);const C=new Function('DCLogic',js+';return Component')(DCLogic);const i=new C(p);i.neu=()=>{const f=document.activeElement,id=f&&f.id&&ziel.contains(f)?f.id:'',p=id?f.selectionStart:0;ziel.textContent='';bau(x,i.renderVals(),ziel);const g=id&&document.getElementById(id);if(g){g.focus();if(g.setSelectionRange)g.setSelectionRange(p,p)}};i.neu()}
async function zeige(n,ziel){try{await stelle(n,{},ziel)}catch(e){ziel.textContent='Die Seite konnte nicht geladen werden. Bitte noch einmal öffnen.';console.error(e)}await document.fonts.ready;document.documentElement.dataset.fertig='ja'}
