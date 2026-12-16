"use client";
import {useEffect,useId,useRef,useState} from "react";

export type ProductId = "folio"|"nerve"|"roadflow"|"rewindrive"|"apordia"|"pulso";
const details = {
 folio:{name:"Folio",tag:"TU AGENDA DIGITAL",color:"#eac28c",labels:["Organiza tus días","Escribe tus ideas","Llévalas contigo"]},
 nerve:{name:"NERVE",tag:"GESTIÓN MÉDICA",color:"#5ad6cc",labels:["Agenda médica","Expedientes clínicos","Organización del consultorio"]},
 roadflow:{name:"RoadFlow",tag:"VIAJES CONECTADOS",color:"#60a5fa",labels:["Navegación","Caravana","Música compartida"]},
 rewindrive:{name:"Rewindrive",tag:"TU DASHCAM DIGITAL",color:"#fb8b83",labels:["Graba tu recorrido","Conserva el momento","Revisa tus clips"]},
 apordia:{name:"Apordia",tag:"GASTOS COMPARTIDOS",color:"#6ee7b7",labels:["Registra gastos","Reparte los pagos","Consulta balances"]},
 pulso:{name:"Pulso Club",tag:"GESTIÓN DEPORTIVA",color:"#c5e879",labels:["Organiza equipos","Programa partidos","Gestiona tu liga"]},
};
const panel = "#152338";
const muted = "#a8b7cc";
const ease=(t:number)=>t*t*(3-2*t);
const wave=(t:number)=>.5-.5*Math.cos(t*Math.PI*2);
export function ProductScene({id,progress=0}: {id:ProductId;progress?:number}) {
 const uid=useId(), d=details[id], t=((progress%1)+1)%1, step=Math.min(2,Math.floor(t*3)), k=t*3-step, pulse=wave(k), a=d.color;
 const label=(s:string,x:number,y:number,size=13,fill=muted,weight=500)=><text x={x} y={y} fontSize={size} fill={fill} fontWeight={weight}>{s}</text>;
 const rect=(x:number,y:number,w:number,h:number,r=10,fill=panel,stroke="#ffffff1b")=><rect x={x} y={y} width={w} height={h} rx={r} fill={fill} stroke={stroke}/>;
 const tick=(x:number,y:number,on:boolean)=><g><circle cx={x} cy={y} r="9" fill={on?a:"#28394f"}/>{on&&<path d={`M${x-4} ${y} l3 3 5 -6`} fill="none" stroke="#0c1624" strokeWidth="2" strokeLinecap="round"/>}</g>;
 return <svg viewBox="0 0 640 360" width="100%" height="100%" role="img" aria-label={d.name+" — "+d.labels[step]} xmlns="http://www.w3.org/2000/svg" style={{display:"block",fontFamily:"system-ui, -apple-system, sans-serif"}}>
 <defs><radialGradient id={uid+"-bg"} cx="80%" cy="25%" r="90%"><stop stopColor={a} stopOpacity=".22"/><stop offset="1" stopColor="#0b1422" stopOpacity="1"/></radialGradient></defs>
 <rect width="640" height="360" fill="#0b1422"/><rect width="640" height="360" fill={`url(#${uid}-bg)`}/>
 {Array.from({length:10},(_,i)=><path key={i} d={`M${i*72} 0V360 M0 ${i*40}H640`} stroke="#ffffff" opacity=".025"/>)}
 {label(d.tag,28,42,10,a,700)}{label(d.name,28,83,28,"#f6f8fc",750)}
 <rect x="28" y="103" width="35" height="3" rx="2" fill={a}/>
 <g transform={`translate(0,${-3*wave(t)})`}>
 {id==="folio"&&<g>
 {rect(226,30,380,278,19,"#101b29","#ffffff35")}{rect(238,42,356,254,11,"#ede5d4","#eee")}
 <path d="M416 45V294" stroke="#b9ad99" strokeWidth="2"/>{label("DICIEMBRE",254,67,10,"#8e7761",700)}{label("Mi agenda",254,92,20,"#3e362e",750)}
 {["L","M","M","J","V","S","D"].map((v,i)=><text key={i} x={258+i*21} y="118" fontSize="9" fill="#756657">{v}</text>)}
 {Array.from({length:21},(_,i)=><g key={i}>{i===8+step&&<circle cx={262+i%7*21} cy={137+Math.floor(i/7)*24-3} r="10" fill="#c2a278"/>}{label(String(i+1),258+i%7*21,137+Math.floor(i/7)*24,10,"#54483b")}</g>)}
 {label("Notas del día",432,72,14,"#4a392b",700)}
 {["Planificar semana","Ideas de proyecto","Recordatorios"].map((v,i)=><g key={v}><rect x="432" y={94+i*39} width="13" height="13" rx="3" fill={i<=step?"#b49468":"none"} stroke="#a7957c"/>{label(v,451,105+i*39,10,"#4a392b")}</g>)}
 {Array.from({length:4},(_,i)=><path key={i} d={`M432 ${221+i*13}H576`} stroke="#b9ac96" opacity=".6"/>)}
 <path d={`M416 43 Q${416+35*pulse} 167 416 295`} fill="none" stroke="#fff9eb" strokeWidth="3"/>
 </g>}
 {id==="nerve"&&<g>
 {rect(232,34,376,268,18,"#101b29","#ffffff30")}{rect(246,48,348,240,11,"#192c3b")}
 {label("Consultorio",260,74,15,"#f4f8fa",700)}{label("AGENDA",260,101,10,a,800)}
 {Array.from({length:5},(_,i)=><g key={i}>{rect(260+i*63,113,56,32,7,i===step?a:"#243c4a")}{label(String(14+i),274+i*63,134,13,i===step?"#16353c":"#cfe5e7",700)}</g>)}
 {["Consulta general","Seguimiento","Nueva cita"].map((v,i)=><g key={v}>{rect(260,158+i*35,320,29,7,i===step?"#245b60":"#213746")}{tick(276,172+i*35,i<=step)}{label(v,293,176+i*35,12,"#e4f0f0")}{label(["09:00","11:30","13:00"][i],531,176+i*35,10,muted)}</g>)}
 </g>}
 {id==="roadflow"&&<g>
 {rect(225,32,384,270,18,"#172b33","#ffffff38")}
 {Array.from({length:7},(_,i)=><path key={i} d={`M230 ${45+i*38} Q420 ${120+i*28} 605 ${20+i*46}`} stroke="#40554f" strokeWidth="8" fill="none"/>)}
 {Array.from({length:6},(_,i)=><path key={i} d={`M${245+i*61} 34 L${290+i*51} 300`} stroke="#374c50" strokeWidth="5"/>)}
 <path d="M250 260 L315 214 Q350 190 372 151 L415 91 Q435 66 476 86 L578 125" stroke="#0b1323" strokeWidth="15" fill="none" strokeLinecap="round"/><path d="M250 260 L315 214 Q350 190 372 151 L415 91 Q435 66 476 86 L578 125" stroke="#3395ff" strokeWidth="8" fill="none" strokeLinecap="round"/>
 {[[315+45*ease(k),214-55*ease(k)],[395,122],[475,86]].map(([x,y],i)=><g key={i}><circle cx={x} cy={y} r="13" fill={i===0?"#ffffff":a} stroke="#162a40" strokeWidth="3"/><path d={`M${x} ${y-6} l5 10 -5 -3 -5 3Z`} fill="#173455"/></g>)}
 {rect(240,44,154,53,10,"#103c75","#4ea0ff")}{label("↗  Sigue la ruta",252,65,12,"#fff",700)}{label("Caravana conectada",252,84,9,"#c5dcff")}
 {rect(391,245,202,43,12,"#101c31","#ffffff35")}{label("♫",406,271,19,a,800)}{label("Música del viaje",429,271,12,"#f7faff",650)}
 </g>}
 {id==="rewindrive"&&<g>
 {rect(231,35,375,235,18,"#182b41","#ffffff40")}<rect x="243" y="47" width="351" height="211" rx="10" fill="#34506b"/>
 <path d="M243 150L315 90 365 150 427 72 517 150 594 113V258H243Z" fill="#263e50"/><path d="M243 174L340 130 395 174 475 122 594 174V258H243Z" fill="#45675d"/>
 <path d="M399 150H438L560 258H275Z" fill="#253142"/><path d="M419 160 L419 258" stroke="#f0e3bb" strokeWidth="3" strokeDasharray="13 13" strokeDashoffset={-28*k}/>
 <circle cx="259" cy="63" r="5" fill="#fb5c5c" opacity={.6+.4*pulse}/>{label("REC",270,67,12,"#fff",750)}
 {rect(494,57,88,29,7,"#122238d9")}{label("00:"+String(12+Math.floor(k*8)).padStart(2,"0"),505,76,12,"#fff")}
 {rect(248,280,340,13,7,"#293c4f")}<rect x="248" y="280" width={70+245*k} height="13" rx="7" fill={a}/>{rect(450,222,128,27,13,step===1?a:"#172437","#ffffff32")}{label(step===1?"✓ Guardado":"Guardar clip",469,240,11,step===1?"#281e26":"#fff",750)}
 </g>}
 {id==="apordia"&&<g>
 {rect(235,34,370,269,18,"#102b26","#ffffff33")}{label("Gastos del viaje",253,65,16,"#ecfff6",750)}{label("Saldo compartido",253,86,11,"#a9d2c4")}
 {rect(251,100,337,63,12,"#1e4c40","#78e8b455")}{label("$ 1,240",268,140,28,"#f3fff8",800)}{label("MXN",490,139,12,a,700)}
 {["Combustible","Comida","Hospedaje"].map((v,i)=><g key={v}>{rect(251,176+i*34,337,28,7,i===step?"#296551":"#1a3c34")}{tick(267,190+i*34,i<=step)}{label(v,283,194+i*34,12,"#f0faf6")}{label(["$ 460","$ 280","$ 500"][i],520,194+i*34,11,a,650)}</g>)}
 </g>}
 {id==="pulso"&&<g>
 {rect(231,35,376,268,18,"#192c2b","#ffffff35")}{rect(244,48,350,172,9,"#266145")}
 <g stroke="#c7f5b6" fill="none" opacity=".7"><rect x="255" y="58" width="328" height="152" rx="2"/><path d="M419 58V210 M255 101H301V167H255 M583 101H537V167H583"/><circle cx="419" cy="134" r="29"/></g>
 {[[313,91],[313,176],[387,134],[465,97],[465,171],[543,134]].map(([x,y],i)=><circle key={i} cx={x+(i%2?1:-1)*12*pulse} cy={y} r="9" fill={i<3?"#e4f7b5":"#67b2ed"} stroke="#16332a" strokeWidth="2"/>)}
 <circle cx={389+65*ease(k)} cy={134-22*pulse} r="5" fill="#fff"/>
 {rect(244,231,350,55,10,"#203b35")}{label("Jornada 04",258,252,13,"#f3f9e9",750)}{label(["Equipos registrados","Calendario de partidos","Clasificación de liga"][step],258,270,11,a,650)}{label("✓",563,263,20,a,800)}
 </g>}
 </g>
 {d.labels.map((s,i)=><g key={s} opacity={i===step?1:.5}><circle cx="34" cy={143+i*30} r="3" fill={a}/>{label(s,45,147+i*30,11,i===step?"#fff":muted,i===step?700:500)}</g>)}
 {label("JECAMAVI",28,331,10,"#8fa1b6",750)}{[0,1,2].map(i=><rect key={i} x={157+i*25} y="326" width="18" height="3" rx="2" fill={i===step?a:"#ffffff25"}/>)}
 </svg>;
}
export default function ProductMotion({id}: {id:ProductId}) {
 const ref=useRef<HTMLDivElement>(null), elapsedRef=useRef(0), [progress,setProgress]=useState(0),[paused,setPaused]=useState(false);
 useEffect(()=>{const el=ref.current;if(!el)return;const media=window.matchMedia("(prefers-reduced-motion: reduce)");let visible=false,frame=0,last=0;
 const draw=(now:number)=>{if(visible&&!paused&&!media.matches){if(last)elapsedRef.current+=Math.min(now-last,60);last=now;setProgress((elapsedRef.current%6000)/6000);frame=requestAnimationFrame(draw);}else last=0;};
 const sync=()=>{cancelAnimationFrame(frame);last=0;if(visible&&!paused&&!media.matches)frame=requestAnimationFrame(draw);};
 const obs=new IntersectionObserver(([e])=>{visible=e.isIntersecting;sync();});obs.observe(el);media.addEventListener("change",sync);return()=>{obs.disconnect();media.removeEventListener("change",sync);cancelAnimationFrame(frame);};},[paused]);
 return <div ref={ref} className="relative aspect-video overflow-hidden bg-[#0b1422]"><ProductScene id={id} progress={progress}/><button type="button" onClick={()=>setPaused(v=>!v)} aria-label={paused?"Reproducir animación":"Pausar animación"} className="absolute bottom-2 right-2 rounded-full border border-white/20 bg-black/60 text-white text-xs w-7 h-7">{paused?"▶":"Ⅱ"}</button></div>;
}
