const tex=(x,brut)=>{try{return x?katex.renderToString(x,{throwOnError:true,strict:false}):brut}catch(e){return brut}};
(()=>{"use strict";
const D=window.DONNEES,$=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const nb=(x,d=0)=>Number(x).toLocaleString("fr-FR",{minimumFractionDigits:d,maximumFractionDigits:d});
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const net=s=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/₂/g,"2").replace(/₃/g,"3").replace(/₄/g,"4").toLowerCase();
const mem={lire(k,d){try{return JSON.parse(localStorage.getItem("bftsim-guide-"+k))??d}catch{return d}},ecrire(k,v){try{localStorage.setItem("bftsim-guide-"+k,JSON.stringify(v))}catch{}}};
document.documentElement.classList.add("js");

/* --- calculs repris du moteur (vérifiés contre calculatricesCas.json) --- */
const RATION=[[.1,.30],[1,.10],[5,.06],[20,.04],[100,.03],[250,.02],[500,.015],[2000,.012]];
const taux=w=>{w=Math.max(1e-3,w);if(w<=RATION[0][0])return RATION[0][1];for(let i=1;i<RATION.length;i++){const[a,x]=RATION[i-1],[b,y]=RATION[i];if(w<=b)return x+(Math.log(w)-Math.log(a))/(Math.log(b)-Math.log(a))*(y-x)}return RATION.at(-1)[1]};
const ration=(n,w,part=1)=>taux(w)*n*w/1000*part;
const partO2=o=>Math.min(1,Math.max(0,(o-2.5)/.5));
const carbone=(kg,prot,dco,o2)=>16.14*(kg*prot/100/6.25*.5)/dco*(o2==null?1:partO2(o2));
const nh3=(tan,ph,t)=>tan/(1+10**(.09018+2729.92/(t+273.15)-ph));
window.CALCULS={taux,ration,carbone,nh3};

/* --- navigation --- */
const secs=$$("section.ch"),nav=$("nav.som"),lus=new Set(mem.lire("lus",[]));
const chap=secs.filter(s=>/^\d/.test(s.dataset.n||"")),ann=secs.filter(s=>/^[A-F]$/.test(s.dataset.n||""));
const lien=s=>`<a href="#${s.id}"><i>${s.dataset.n||""}</i><span>${s.dataset.t}</span></a>`;
nav.innerHTML=`<p>Guide</p><a href="#accueil"><i></i><span>Accueil</span></a>${chap.map(lien).join("")}<p>Annexes</p>${ann.map(lien).join("")}`;
secs.forEach((s,i)=>{const a=secs[i-1],b=secs[i+1],d=document.createElement("div");d.className="suite";d.innerHTML=(a?`<a href="#${a.id}"><small>Précédent</small>${a.dataset.t}</a>`:"")+(b?`<a href="#${b.id}"><small>Suivant</small>${b.dataset.t}</a>`:"");s.append(d)});
let cour=null;
function maj(){const h=document.documentElement,m=h.scrollHeight-innerHeight,p=m>0?scrollY/m:1;$(".avance").style.width=100*p+"%";if(p>.9&&cour?.dataset.n&&!lus.has(cour.id)){lus.add(cour.id);mem.ecrire("lus",[...lus]);marque()}}
const marque=()=>$$("a",nav).forEach(a=>{const id=a.hash.slice(1);a.classList.toggle("lu",lus.has(id));id===cour?.id?a.setAttribute("aria-current","page"):a.removeAttribute("aria-current")});
function aller(){const id=decodeURIComponent(location.hash.slice(1))||"accueil",el=document.getElementById(id),s=el?.closest("section.ch")||secs[0],neuf=s!==cour;cour=s;secs.forEach(x=>x.classList.toggle("vu",x===s));nav.classList.remove("ouvert");$("#menu").setAttribute("aria-expanded","false");document.title=(s.dataset.n?s.dataset.t+" | ":"")+"Guide BFTSim";if(el&&el!==s)el.scrollIntoView();else if(neuf)scrollTo({top:0,behavior:"instant"});marque();setTimeout(maj,50)}
addEventListener("hashchange",aller);addEventListener("scroll",maj,{passive:true});
$("#menu").onclick=()=>{const o=nav.classList.toggle("ouvert");$("#menu").setAttribute("aria-expanded",o)};
$(".imp").onclick=()=>print();

/* --- petits outils --- */
const puces=(el,items,choisir,init=0)=>{el.innerHTML=items.map((t,i)=>`<button type="button" aria-pressed="false">${t}</button>`).join("");const bs=$$("button",el),f=i=>{bs.forEach((b,j)=>b.setAttribute("aria-pressed",i===j));choisir(i)};bs.forEach((b,i)=>b.onclick=()=>f(i));f(init);return f};
const curseurs=(racine,f)=>{const m=()=>{$$("input[type=range]",racine).forEach(i=>{const b=$("b",i.closest("label"));if(b)b.textContent=nb(i.value,(i.step.split(".")[1]||"").length)+(i.dataset.u||"")});f()};racine.addEventListener("input",m);m()};
const petit=()=>innerWidth<641;
const v=id=>+$("#"+id).value;
const telecharger=(nom,txt)=>{const a=document.createElement("a");a.href=URL.createObjectURL(new Blob(["\ufeff"+txt],{type:"text/csv;charset=utf-8"}));a.download=nom;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4000)};

/* --- chapitre 2 --- */
puces($("#o-besoin .puces"),D.besoins.map(b=>b.q),i=>{const b=D.besoins[i];$("#o-besoin .sortie").innerHTML=`<h3>Page « ${b.page} »</h3><p>${b.fait}</p><p><strong>Il faut :</strong> ${b.faut}</p><p><strong>Attention :</strong> ${b.att}</p>`});

/* --- chapitre 3 --- */
const zones=$$("#simulateur .bassin [data-z]"),zone=k=>{const z=D.zones[k];zones.forEach((g,i)=>{const o=g.dataset.z===k;g.setAttribute("aria-pressed",o);$$("#zones button")[i]?.setAttribute("aria-pressed",o)});$("#zone").innerHTML=`<h3>${z.t}</h3><p>${z.d}</p><div class="duo"><div><strong>À mesurer</strong><p>${z.m}</p></div><div><strong>À surveiller</strong><p>${z.f}</p></div></div><p class="note">Formules : <a href="#annexe-a" data-gr="${z.g}">annexe A, partie ${z.g}</a></p>`;$("#zone a").onclick=()=>filA(z.g)};
zones.forEach(g=>{g.setAttribute("role","button");g.setAttribute("tabindex","0");g.setAttribute("aria-label",D.zones[g.dataset.z].t);g.onclick=()=>zone(g.dataset.z);g.onkeydown=e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();zone(g.dataset.z)}}});puces($("#zones"),zones.map(g=>D.zones[g.dataset.z].t),i=>zone(zones[i].dataset.z),zones.findIndex(g=>g.dataset.z==="poisson"));

curseurs($("#o-nh3"),()=>{const t=v("tan"),p=v("ph"),c=v("tc"),x=nh3(t,p,c),e=x>.08?["mal","Au-dessus du repère : baissez la ration, vérifiez le pH"]:x>.05?["att","Proche du repère : à surveiller"]:["ok","Sous le repère"];
$("#nh3-s").innerHTML=`<div class="gr">${nb(x,3)} <small>mg N/L de NH₃ libre</small></div><p style="margin-top:.8rem"><span class="etat ${e[0]}">${e[1]}</span></p><p>Soit ${nb(100*x/t,1)} % du TAN mesuré.</p>`;
const W=petit()?380:680,H=210,X=q=>50+(q-6.5)/2.5*(W-70),max=Math.max(.2,nh3(t,9,c)),Y=y=>H-32-y/max*(H-52);let d="";for(let q=6.5;q<=9.001;q+=.05)d+=(d?"L":"M")+X(q).toFixed(1)+" "+Y(nh3(t,q,c)).toFixed(1);
$("#nh3-g").innerHTML=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="NH₃ libre selon le pH, pour le TAN et la température choisis"><g font-size="13" fill="#5E5D59">${[6.5,7,7.5,8,8.5,9].map(q=>`<text x="${X(q)}" y="${H-10}" text-anchor="middle">${nb(q,1)}</text>`).join("")}<text x="44" y="${Y(0)+4}" text-anchor="end">0</text><text x="44" y="${Y(max)+4}" text-anchor="end">${nb(max,2)}</text><text x="56" y="${Y(.08)-6}" fill="#A8472A">repère 0,08</text><text x="${W-20}" y="${H-38}" text-anchor="end">pH</text></g><line x1="50" x2="${W-20}" y1="${Y(0)}" y2="${Y(0)}" stroke="#141413"/><line x1="50" x2="${W-20}" y1="${Y(.08)}" y2="${Y(.08)}" stroke="#A8472A" stroke-dasharray="5 5"/><path d="${d}" fill="none" stroke="#3F76AB" stroke-width="3"/><circle cx="${X(p)}" cy="${Y(x)}" r="7" fill="#141413"/></svg>`});
$("#o-repas").addEventListener("change",()=>$("#o-repas").dispatchEvent(new Event("input")));
curseurs($("#o-repas"),()=>{const w=v("pm"),r=ration(v("nb"),w,v("pt")/100),o=v("ox"),c=carbone(r,v("pr"),+$("#sc").value,o);$("#repas-s").innerHTML=`<div><div class="gr">${nb(r,1)} <small>kg d’aliment par jour</small></div><p>${nb(100*taux(w)*v("pt")/100,1)} % de la biomasse, qui est de ${nb(v("nb")*w/1000)} kg.</p></div><div><div class="gr">${nb(c,1)} <small>kg de source de carbone</small></div><p>${partO2(o)===0?'<span class="etat mal">Oxygène trop bas : aucun carbone</span>':partO2(o)<1?'<span class="etat att">Dose réduite car l’oxygène est bas</span>':"Dose complète, en mode « une fois par jour »."}</p></div>`});

/* --- barres --- */
const barres=(lignes,max,fmt)=>lignes.map(l=>`<button type="button" class="brr" data-k="${esc(l.k??"")}"><span>${l.t}</span><i><b style="width:${100*l.v/max}%;background:${l.c}"></b></i><em>${fmt(l)}</em></button>`).join("");
const pr=D.preuve;$("#preuve-g").innerHTML=barres(pr.map(p=>({k:p.s,t:p.t,v:p.n,c:p.c})),Math.max(...pr.map(p=>p.n)),l=>l.v);
$$("#preuve-g .brr").forEach(b=>b.onclick=()=>{filB(b.dataset.k);location.hash="annexe-b"});

/* --- fiche de résultat --- */
{const maf=()=>{$("#f-out").textContent=[["Résultat","nom"],["Scénario","sce"],["Version","ver"],["Date","dat"],["Réglages","reg"],["Personne","per"]].map(([t,k])=>(t+" ").padEnd(11,".")+" "+($("#f-"+k).value||"à remplir")).join("\n")+"\nCalage .... "+($("#f-cal").value||"à faire avec les mesures du bassin")};const d=new Date();$("#f-dat").value=[d.getFullYear(),String(d.getMonth()+1).padStart(2,"0"),String(d.getDate()).padStart(2,"0")].join("-");$("#o-fiche").addEventListener("input",maf);maf();
$("#f-cop").onclick=async()=>{let ok=false;try{await navigator.clipboard.writeText($("#f-out").textContent);ok=true}catch{const r=document.createRange();r.selectNodeContents($("#f-out"));const s=getSelection();s.removeAllRanges();s.addRange(r);try{ok=document.execCommand("copy")}catch{}}$("#f-ok").textContent=ok?"Fiche copiée":"Texte sélectionné : faites Ctrl + C"}}

/* --- chapitre 5 --- */
const dess=i=>{const L=D.essais.filter(e=>i===0||(i===1)===e.b),W=petit()?380:700,h=58,G=petit()?92:150,H=L.length*h+30,X=g=>G+g/430*(W-G-65);
$("#essais-g").innerHTML=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Poids mesuré et poids calculé pour chaque essai">${L.map((e,j)=>{const y=j*h+8,p=e.p;return`<g data-e="${e.n}" style="cursor:pointer"><rect x="0" y="${y-4}" width="${W}" height="${h-6}" fill="transparent"/><text x="0" y="${y+20}" font-size="15" font-weight="600">${e.n}</text><text x="0" y="${y+37}" font-size="13" fill="#5E5D59">${e.b?"biofloc":"eau claire"}</text><rect x="${G}" y="${y+4}" width="${X(e.m)-G}" height="16" rx="4" fill="#141413"/><rect x="${G}" y="${y+23}" width="${X(e.c)-G}" height="16" rx="4" fill="#D97757"/><text x="${X(Math.max(e.m,e.c))+10}" y="${y+27}" font-size="16" font-weight="600">${p>0?"+":"−"}${nb(Math.abs(p))} %</text></g>`}).join("")}<g font-size="13" fill="#5E5D59"><rect x="${G}" y="${H-16}" width="12" height="12" rx="3" fill="#141413"/><text x="${G+18}" y="${H-5}">mesuré</text><rect x="${G+90}" y="${H-16}" width="12" height="12" rx="3" fill="#D97757"/><text x="${G+108}" y="${H-5}">calculé</text></g></svg>`;
const det=n=>{const e=D.essais.find(x=>x.n===n);$("#essais-d").innerHTML=`<p><strong>${e.n}.</strong> ${e.d} Mesuré ${nb(e.m,1)} g, calculé ${nb(e.c,1)} g. ${e.l?`<a href="${e.l}">${e.s}</a>`:e.s}</p>`};$$("#essais-g [data-e]").forEach(g=>g.onclick=()=>det(g.dataset.e));det(L[0].n)};
puces($("#o-essais .puces"),["Tous","Biofloc","Eau claire"],dess);
puces($("#o-sens .puces"),["Biologie et aliment","Réglages de l’éleveur"],i=>{const L=D.sens.filter(s=>s.r===(i===1)).slice(0,12),P=petit(),W=P?380:700,h=P?50:36,H=L.length*h+34,X=g=>P?28+g/700*(W-60):230+g/700*(W-250);
$("#sens-g").innerHTML=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Poids final aux deux bornes de chaque paramètre"><line x1="${X(498)}" x2="${X(498)}" y1="0" y2="${H-24}" stroke="#141413" stroke-dasharray="4 4"/><text x="${X(498)}" y="${H-6}" font-size="13" text-anchor="middle">498 g, départ</text>${L.map((s,j)=>{const a=Math.min(s.a,s.b),b=Math.max(s.a,s.b),y=j*h+(P?20:4);return`<text x="0" y="${P?y-3:y+18}" font-size="14">${esc(s.t)}</text><rect x="${X(a)}" y="${y+5}" width="${Math.max(3,X(b)-X(a))}" height="17" rx="5" fill="#6A9BCC"/><text x="${X(a)-6}" y="${y+18}" font-size="12.5" text-anchor="end" fill="#5E5D59">${nb(a)}</text><text x="${X(b)+6}" y="${y+18}" font-size="12.5" fill="#5E5D59">${nb(b)}</text>`}).join("")}</svg>`});
{const T=[[23,306],[28,383],[32,314]];$("#temp-g").innerHTML=barres(T.map(([t,g])=>({t:t+" °C",v:g,c:t===32?"#D97757":"#788C5D"})),383,l=>l.v+" g").replace(/<button type="button"/g,"<div").replace(/<\/button>/g,"</div>")}

/* --- chapitre 6 --- */
{const S=["Tout",...new Set(D.cas.map(c=>c.s))];puces($("#o-cas .puces"),S,i=>{$("#o-cas .sortie").innerHTML=D.cas.filter(c=>!i||c.s===S[i]).map((c,j)=>`<details ${j===0?"open":""}><summary>${c.t}</summary><p><strong>Question :</strong> ${c.q}</p><p><strong>Dans l’app :</strong> ${c.a}</p><p><strong>À mesurer :</strong> ${c.m}</p><p><strong>Limite :</strong> ${c.l}</p></details>`).join("")})}

/* --- chapitre 7 --- */
const faits=new Set(mem.lire("faits",[]));
const cocher=(el,liste,pre,apres)=>{el.innerHTML=liste.map((t,i)=>`<label class="coche"><input type="checkbox" value="${pre+i}" ${faits.has(pre+i)?"checked":""}><span>${t}</span></label>`).join("");$$("input",el).forEach(c=>c.onchange=()=>{c.checked?faits.add(c.value):faits.delete(c.value);mem.ecrire("faits",[...faits]);apres?.()})};
puces($("#o-phase .puces"),D.phases.map(p=>p.t),i=>{const p=D.phases[i],s=$("#o-phase .sortie");s.innerHTML=`<p><strong>Durée proposée :</strong> ${p.d}</p><div class="li"></div><p style="margin-top:1rem"><strong>On passe à la suite si</strong> ${p.c}</p>`;cocher($(".li",s),p.l,"p"+i+"-")});
{const o=$("#o-pret");o.innerHTML='<div class="li"></div><div class="bil" aria-live="polite"></div>';const bil=()=>{const m=D.pret.filter((_,i)=>!faits.has("q"+i)),n=D.pret.length-m.length;$(".bil",o).innerHTML=`<div class="gr" style="margin-top:1rem">${n} <small>sur ${D.pret.length}</small></div><p>${m.length===0?"Tout est en place. Vous pouvez fixer la date de mise en eau.":n<4?"Commencez par la phase 1. Il manque encore des bases.":"Presque prêt. Il reste "+m.length+" point"+(m.length>1?"s":"")+" à régler avant la mise en eau."}</p>`};cocher($(".li",o),D.pret,"q",bil);bil()}

/* --- chapitre 8 --- */
let graine=(Math.random()*1e6)|0,plan=[];
const alea=g=>()=>{g=g+0x6D2B79F5|0;let t=Math.imul(g^g>>>15,1|g);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const nomT=i=>i?"Traitement "+String.fromCharCode(64+i):"Témoin",coulT=["#E3DACC","#BCD1CA","#A9C5E0","#EBB49E","#CBCADB","#B9C4A4"];
const jours=j=>{const p=D.protocoles[$("#e-p").value],s=j%7,a=["température","O₂","pH","aliment distribué","morts"];if(p.tan.includes(s))a.push("TAN","nitrite");if(p.no3.includes(s))a.push("nitrate","phosphate");if(p.tss.includes(s))a.push("MES","cône Imhoff");if(p.alk.includes(s))a.push("alcalinité");if(j%p.pesee_j===0||j===v("e-j"))a.push("pesée de 30 poissons");if(j===v("e-j"))a.push("comptage et poids total à la récolte");return a};
const tirer=()=>{const T=v("e-t"),R=v("e-r"),r=alea(graine);plan=[];for(let t=0;t<T;t++)for(let k=0;k<R;k++)plan.push(t);for(let i=plan.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[plan[i],plan[j]]=[plan[j],plan[i]]}};
const essai=()=>{tirer();const T=v("e-t"),R=v("e-r"),n=T*R,par=Math.round(v("e-v")*v("e-d")),dl=T*(R-1),q=D.t[Math.min(dl,D.t.length)-1],delta=q*v("e-cv")*Math.sqrt(2/R);let tan=0,mes=0,pes=0;for(let j=0;j<=v("e-j");j++){const a=jours(j);tan+=a.includes("TAN");mes+=a.includes("MES");pes+=a.includes("pesée de 30 poissons")}
$("#essai-s").innerHTML=`<div class="duo"><div><div class="gr">${n} <small>bacs, ${nb(n*par)} poissons</small></div><p>${nb(par)} poissons par bac. Prévoyez aussi une réserve pour les pertes du transport.</p></div><div><div class="gr">${nb(delta)} % <small>de différence minimale visible</small></div><p>${delta>25?'<span class="etat mal">Essai trop faible : ajoutez des bacs</span>':delta>15?'<span class="etat att">Seuls les gros effets seront visibles</span>':'<span class="etat ok">Assez sensible pour un effet moyen</span>'}</p></div></div><p>Travail d’analyse pour tout l’essai : <strong>${nb(tan*n)}</strong> dosages de TAN et autant de nitrite, <strong>${nb(mes*n)}</strong> MES, <strong>${nb(pes*n)}</strong> pesées.</p>`;
$("#essai-b").innerHTML=plan.map((t,i)=>`<div class="bac" style="background:${coulT[t]}"><b>${i+1}</b>${nomT(t)}</div>`).join("")};
$("#e-p").addEventListener("change",essai);curseurs($("#o-essai"),essai);
$("#e-tir").onclick=()=>{graine=(Math.random()*1e6)|0;essai()};
$("#e-csv1").onclick=()=>telecharger("plan_essai_bftsim.csv","Bac;Traitement;Volume (m³);Poissons;Numéro du tirage\r\n"+plan.map((t,i)=>[i+1,nomT(t),String(v("e-v")).replace(".",","),Math.round(v("e-v")*v("e-d")),graine].join(";")).join("\r\n"));
const collecte=()=>{const C=["Jour","Date","Bac","Traitement","Heure","Température (°C)","O₂ (mg/L)","pH","TAN (mg N/L)","Nitrite (mg N/L)","Nitrate (mg N/L)","Phosphate (mg P/L)","Alcalinité (mg CaCO₃/L)","MES (mg/L)","Imhoff (mL/L)","Aliment (kg)","Morts","Poids moyen (g)","Poissons pesés","Carbone (kg)","Bicarbonate (kg)","Sel (kg)","Purge (m³)","Eau neuve (m³)","Compteur électrique (kWh)","Poissons récoltés","Biomasse récoltée (kg)","Personne","Remarques","À mesurer ce jour"],L=[C.join(";")];for(let j=0;j<=v("e-j");j++)plan.forEach((t,i)=>L.push([j,"",i+1,nomT(t),...Array(C.length-5).fill(""),jours(j).join(", ")].join(";")));telecharger("fiche_collecte_bftsim.csv",L.join("\r\n"))};
$("#e-csv2").onclick=collecte;$("#d-csv").onclick=collecte;

/* --- chapitre 9 : fiches --- */
{const v9=$("#fiche-v");puces($("#o-fiches .puces"),D.fiches.map(f=>f.n),i=>{const f=D.fiches[i],n=f.l.length?0:8,l=f.l.length?f.l:Array.from({length:n},()=>f.c.map(()=>""));
v9.innerHTML=`<h3>${f.n}</h3><p><span class="etat ok">${f.q}</span></p><p>${f.a}</p><div class="tab grille ${f.c.length>10?"large":""}"><table><thead><tr>${f.c.map(c=>`<th>${c}</th>`).join("")}</tr></thead><tbody>${l.map(x=>`<tr>${x.map(y=>`<td>${y===""?"&nbsp;":y}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`});
$("#fi-p").onclick=()=>{const large=!!$(".large",v9),st=document.createElement("style");st.textContent=`@page{size:A4 ${large?"landscape":"portrait"};margin:10mm}`;document.head.append(st);document.body.classList.add("une-fiche");print();document.body.classList.remove("une-fiche");st.remove()}}

/* --- chapitre 10 : capteurs --- */
{const P=$("#o-photo .photo"),S=$("#o-photo .sortie"),f=i=>{const p=D.photo[i];S.innerHTML=`<h3>${i+1}. ${p.t}</h3><p>${p.d}</p>`;$$("button",P).forEach((b,k)=>b.setAttribute("aria-pressed",k===i))};D.photo.forEach((p,i)=>{const b=document.createElement("button");b.type="button";b.textContent=i+1;b.style.cssText=`left:${p.x}%;top:${p.y}%`;b.setAttribute("aria-label",p.t);b.onclick=()=>f(i);P.append(b)});f(0)}
curseurs($("#o-boucle"),()=>{const o=v("b-o"),c=v("b-c"),e=o<=3?["mal","Urgence","Air au maximum, repas arrêté, appel à deux personnes."]:o<c?["att","Sous la consigne","La soufflante accélère jusqu’à retrouver la consigne."]:o<=c+.5?["ok","Dans la zone visée","La soufflante garde son allure."]:["ok","Au-dessus de la consigne","La soufflante ralentit, sans s’arrêter : le floc doit rester en suspension."];$("#b-s").innerHTML=`<span class="etat ${e[0]}">${e[1]}</span><p style="margin-top:.7rem">${e[2]}</p>`});

/* --- chapitre 11 : marge --- */
const marge=x=>{const k=4.68,rec=x.r*(1+x.gs/100),f=x.f*(1-x.ga/100),e=x.k*(1-x.gk/100),fixe=x.c*x.r,av=x.r*(x.p-x.f*x.a-x.k*k)-fixe,brut=rec*(x.p-f*x.a-e*k)-fixe,al=x.r*(x.f-f)*x.a,el=x.r*(x.k-e)*k,re=(rec-x.r)*(x.p-f*x.a-e*k);return{av,ap:brut-x.e,al,el,re,gain:brut-x.e-av}};
window.CALCULS.marge=marge;
curseurs($("#o-marge"),()=>{const x={};for(const k of ["r","p","f","a","k","c","ga","gk","gs","i","e"])x[k]=v("m-"+k);const m=marge(x),mois=m.gain>0?12*x.i/m.gain:null,M=n=>nb(n/1e6,2);
$("#m-s").innerHTML=`<div class="gr">${m.gain>=0?"+":"−"}${M(Math.abs(m.gain))} <small>millions de DA par an</small></div><p>${mois===null?'<span class="etat mal">L’équipement ne se rembourse pas avec ces objectifs</span>':`Équipement remboursé en <strong>${mois<24?nb(mois)+" mois":nb(mois/12,1)+" ans"}</strong>.`} Marge de ${M(m.av)} à ${M(m.ap)} millions de DA.</p>`;
$("#m-g").innerHTML=barres([{t:"Aliment économisé",v:Math.max(0,m.al),c:"#788C5D"},{t:"Électricité économisée",v:Math.max(0,m.el),c:"#6A9BCC"},{t:"Récolte en plus",v:Math.max(0,m.re),c:"#D97757"}],Math.max(m.al,m.el,m.re,1),l=>M(l.v)).replace(/<button type="button"/g,"<div").replace(/<\/button>/g,"</div>")+'<p class="note">En millions de DA par an, avant l’entretien de l’équipement.</p>'});

/* --- chapitre 12 : stratégie --- */
{let k=0;const f=()=>{const n=D.national[k],t=v("n-t")/1000,c=(x,u,l)=>`<div><b>${x}</b><small>${u}</small><p>${l}</p></div>`;$("#n-s").innerHTML=c(nb(n.aliment_t*t),"t par an","d’aliment")+c(nb(n.usines*t,1),"usines","de 6 000 t par an")+c(nb(n.alevins_m*t,1),"millions","d’alevins")+c(nb(n.gwh*t,1),"GWh par an","d’électricité")+c(nb(n.eau_mm3*t,1),"millions de m³","d’eau par an")+c(nb(n.volume_m3*t),"m³","de bassins fermés")+c(nb(n.surface_ha*t),"ha","d’étangs");};
puces($("#o-nat .puces"),D.national.map(n=>n.t),i=>{k=i;if($("#n-s"))f()},1);curseurs($("#o-nat"),f);
const n2=document.createElement("p");n2.className="note";$("#o-nat .puces").after(n2);const dire=()=>n2.textContent=Object.entries(D.national[k].mix).map(([a,b])=>a+" "+b+" %").join(", ");$("#o-nat .puces").addEventListener("click",dire);dire()}
{const S=["Les dix",...new Set(D.objectifs.map(o=>o.c))];puces($("#o-obj .puces"),S,i=>{$("#o-obj .sortie").innerHTML=D.objectifs.map((o,n)=>({...o,n:n+1})).filter(o=>!i||o.c===S[i]).map((o,j)=>`<details ${j===0?"open":""}><summary>${o.n}. ${o.t}</summary><p><span class="etat ok">${o.c}</span></p><p><strong>On le mesure par :</strong> ${o.m}</p><p><strong>Avec :</strong> ${o.q}</p><p><strong>Rôle de l’app :</strong> ${o.a}</p></details>`).join("")})}

/* --- chapitre 12 : probiotiques --- */
{const E=D.probio;puces($("#o-prob .puces"),E.map(e=>e.n),i=>{const e=E[i];$("#o-prob .sortie").innerHTML=`<h3>${e.n}</h3><p><span class="etat ok">${e.s}</span></p><p>${e.r}</p><p class="note">${e.e} <a href="${e.l}">Lire l’étude</a></p>`})}
const probio=x=>{const n=Math.ceil(x.j/x.i),kg=n*x.d*x.v/1000,cout=kg*x.x,al=x.r*x.f*(x.ga/100)*x.a,sv=x.r*(x.gs/100)*(x.pv-x.f*(1-x.ga/100)*x.a);return{n,kg,cout,al,sv,solde:al+sv-cout}};
window.CALCULS.probio=probio;
curseurs($("#o-pro"),()=>{const x={};for(const k of ["v","j","d","i","x","r","f","a","pv","ga","gs"])x[k]=v("p-"+k);const m=probio(x),pk=m.cout/Math.max(1,x.r);
$("#p-s").innerHTML=`<div class="gr">${m.solde>=0?"+":"−"}${nb(Math.abs(m.solde)/1000)} <small>milliers de DA par cycle</small></div><p>${m.n} apports, ${nb(m.kg,1)} kg de produit, ${nb(m.cout/1000)} milliers de DA, soit <strong>${nb(pk,2)} DA par kg de poisson</strong>.</p><p>${m.solde>0?'<span class="etat ok">Le produit se paie si vos deux hypothèses se vérifient</span>':'<span class="etat mal">Le produit coûte plus qu’il ne rapporte avec ces hypothèses</span>'} Aliment économisé ${nb(m.al/1000)}, poissons sauvés ${nb(m.sv/1000)} milliers de DA.</p>`});
curseurs($("#o-nprob"),()=>{const t=v("np-t"),a=v("np-a")/100,s=v("np-s")/100,F=1.6,PA=170,PV=650,c=(x,u,l)=>`<div><b>${x}</b><small>${u}</small><p>${l}</p></div>`;
$("#np-s2").innerHTML=c(nb(t*F*a),"tonnes","d’aliment en moins par an")+c(nb(t*F*a*PA/1e3,1),"millions de DA","de matière première, en grande partie importée")+c(nb(t*s),"tonnes","de poisson sauvées")+c(nb(t*s*PV/1e3,1),"millions de DA","de vente en plus")});

/* --- chapitre 13 : mise à niveau des bassins existants --- */
const niveau=x=>{const vol=x.n*x.v,t0=vol*x.r0*x.c/1000,t1=vol*x.r1*x.c/1000,dt=t1-t0,inv=vol*x.e,kwh=vol*x.w*x.h*365/1000,kg=t1*1000;
return{vol,dt,inv,kwh,parkg:inv/Math.max(1,dt*1000),kwhkg:kwh/Math.max(1,kg),elec:kwh*x.k/Math.max(1,kg)}};
window.CALCULS.niveau=niveau;
curseurs($("#o-maj"),()=>{const x={n:v("mn-n"),v:v("mn-v"),r0:v("mn-r0"),r1:v("mn-r1"),c:v("mn-c"),e:v("mn-e"),w:v("mn-w"),h:v("mn-h"),k:v("mn-k")},m=niveau(x),c=(a,u,l)=>`<div><b>${a}</b><small>${u}</small><p>${l}</p></div>`;
$("#mn-s").innerHTML=`<div class="gr">+${nb(m.dt)} <small>tonnes par an</small></div><p>Sur ${nb(m.vol)} m³ déjà creusés, sans acheter un mètre carré de terrain.</p>`;
$("#mn-s2").innerHTML=c(nb(m.inv/1e6,1),"millions de DA","d’équipement, une seule fois")+c(nb(m.parkg)+" DA","par kg ajouté","la première année, investissement seul")+c(nb(m.kwhkg,1),"kWh par kg","d’électricité d’aération")+c(nb(m.elec)+" DA","par kg","de courant, à ajouter au coût de revient")});

/* --- chapitre 13 : PROBIO MIX --- */
const pdz=x=>{const n=Math.ceil(x.j/x.i),L=n*x.d*x.v/1000,cout=L*x.x;return{n,L,cout,parkg:cout/Math.max(1,x.r),parm3:cout/Math.max(1,x.v)}};
window.CALCULS.pdz=pdz;
curseurs($("#o-pdz"),()=>{const x={v:v("pz-v"),j:v("pz-j"),d:v("pz-d"),i:v("pz-i"),x:v("pz-x"),r:v("pz-r")},m=pdz(x);
$("#pz-s").innerHTML=`<div class="gr">${nb(m.parkg,2)} <small>DA par kg de poisson</small></div><p>${m.n} apports, ${nb(m.L,1)} litres sur le cycle, ${nb(m.cout/1000,1)} milliers de DA, soit ${nb(m.parm3)} DA par m³.</p>`});

/* --- annexes --- */
{const b=$("#no-p");if(b)b.onclick=()=>{const st=document.createElement("style");st.textContent="@page{size:A4 portrait;margin:14mm}";document.head.append(st);document.body.classList.add("une-note");print();document.body.classList.remove("une-note");st.remove()}}

const rech=(q,l)=>{const m=net(q).split(/\s+/).filter(Boolean);return l.filter(x=>m.every(k=>x.z.includes(k)))};
D.formules.forEach(f=>f.z=net([f.n,f.t,f.f,f.p].join(" ")));D.params.forEach(p=>p.z=net([p.n,p.r,p.v].join(" ")));D.lexique.forEach(l=>l.z=net(l.join(" ")));
let gA=0,gB=0;const GA=["Toutes",...D.groupes.map(g=>g[0]+". "+g[1])],GB=["Tous",...pr.map(p=>p.s+" "+p.t)];
const lA=()=>{const r=rech($("#qa").value,D.formules).filter(f=>!gA||f.n[0]===D.groupes[gA-1][0]);$("#ca").textContent=`${r.length} formule${r.length>1?"s":""}`;$("#la").innerHTML=r.map(f=>`<article><h4>${f.n}. ${f.t}</h4><p class="eq">${tex(f.x,f.f)}</p><p class="note">${f.v}${f.l?" Code : "+f.l:""}</p></article>`).join("")||"<p>Aucune formule. Essayez un mot plus court.</p>"};
const lB=()=>{const r=rech($("#qb").value,D.params).filter(p=>!gB||p.s===pr[gB-1].s);$("#cb").textContent=`${r.length} paramètre${r.length>1?"s":""}`;$("#lb").innerHTML=r.map(p=>`<article><h4>${p.s} ${p.n}</h4><p>${p.r}</p><p><strong>Valeur :</strong> ${p.v}</p>${p.pl?`<p><strong>Plage publiée :</strong> ${p.pl}</p>`:""}${p.ref?`<p><strong>Référence :</strong> ${p.ref}</p>`:""}${p.av?`<p class="note">${p.av}</p>`:""}</article>`).join("")||"<p>Aucun paramètre. Essayez un mot plus court.</p>"};
const cA=puces($("#pa"),GA,i=>{gA=i;lA()}),cB=puces($("#pb"),GB,i=>{gB=i;lB()});
const filA=g=>{$("#qa").value="";cA(D.groupes.findIndex(x=>x[0]===g)+1)},filB=s=>{$("#qb").value="";cB(pr.findIndex(x=>x.s===s)+1)};
$("#qa").oninput=lA;$("#qb").oninput=lB;
const lF=()=>{const r=rech($("#qf").value,D.lexique);$("#cf").textContent=`${r.length} mot${r.length>1?"s":""}`;$("#lf").innerHTML=r.map(l=>`<article><h4>${l[0]}</h4><p>${l[1]}</p></article>`).join("")||"<p>Ce mot n’est pas encore dans le lexique.</p>"};$("#qf").oninput=lF;lF();
{const f=()=>{const[k,u]=$("#cv-u").value.split("|"),x=v("cv-v")/k;$("#cv-s").innerHTML=nb(x,x<10?2:0)+` <small>${u}</small>`};$("#o-conv").addEventListener("input",f);$("#o-conv").addEventListener("change",f);f()}

/* --- recherche générale --- */
const idx=secs.flatMap(s=>[{t:s.dataset.t,o:s.dataset.n?(/\d/.test(s.dataset.n)?"Chapitre ":"Annexe ")+s.dataset.n:"Guide",h:s.id},...$$("h2,summary",s).map((h,i)=>{h.id||=s.id+"-"+i;return{t:h.textContent,o:s.dataset.t,h:h.id}})]).map(x=>({...x,z:net(x.t+" "+x.o)}));
const dlg=$("dialog"),ouvrir=()=>{dlg.showModal();$("#q").select();chercher()};
const chercher=()=>{const q=$("#q").value.trim();if(!q){$("#res").innerHTML="<p>Cherchez un mot : aération, nitrite, protocole, a_E.</p>";return}const a=rech(q,idx).slice(0,8).map(x=>`<a href="#${x.h}">${esc(x.t)}<small>${esc(x.o)}</small></a>`),l=rech(q,D.lexique).slice(0,3).map(x=>`<a href="#annexe-f" data-f="${esc(x[0])}">${x[0]}<small>Lexique : ${x[1]}</small></a>`),p=rech(q,D.params).slice(0,6).map(x=>`<a href="#annexe-b" data-b="${esc(x.n)}">${x.n}<small>Paramètre : ${x.r}</small></a>`),f=rech(q,D.formules).slice(0,5).map(x=>`<a href="#annexe-a" data-a="${x.n}">${x.n}. ${x.t}<small>Formule</small></a>`);
$("#res").innerHTML=[...a,...l,...p,...f].join("")||"<p>Rien trouvé. Essayez un autre mot.</p>";$$("#res a").forEach(x=>x.onclick=()=>{if(x.dataset.a){cA(0);$("#qa").value=x.dataset.a;lA()}if(x.dataset.b){cB(0);$("#qb").value=x.dataset.b;lB()}if(x.dataset.f){$("#qf").value=x.dataset.f;lF()}dlg.close();const el=document.getElementById(x.hash.slice(1));if(el?.tagName==="SUMMARY")el.parentElement.open=true})};
$("#ch").onclick=ouvrir;$("#q").oninput=chercher;$("dialog form").onsubmit=e=>{e.preventDefault();$("#res a")?.click()};$("#ferme").onclick=()=>dlg.close();dlg.onclick=e=>{if(e.target===dlg)dlg.close()};
addEventListener("keydown",e=>{if((e.ctrlKey||e.metaKey)&&e.key==="k"){e.preventDefault();ouvrir()}});
aller();
})();
