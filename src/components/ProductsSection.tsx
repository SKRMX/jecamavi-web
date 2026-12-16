"use client";

import ScrollReveal from "./ScrollReveal";

const products = [
  {name:"Folio",category:"Productividad",description:"Tu agenda digital: apuntes, organización personal y sincronización entre dispositivos.",url:"https://folio-agenda.com",color:"#C4A277",symbol:"▤",words:["Agenda","Notas","Calendario"]},
  {name:"NERVE Health Systems",category:"Salud digital",description:"Organización de consultorios, citas, expedientes y herramientas para profesionales de la salud.",url:"https://nervehealthsystems.com",color:"#5DC4C1",symbol:"✚",words:["Citas","Consultorio","Gestión"]},
  {name:"RoadFlow",category:"Movilidad",description:"Navegación, música y experiencias colaborativas para viajar en carretera.",url:"https://road-flow.com",color:"#65A8F8",symbol:"↗",words:["Rutas","Música","Caravana"]},
  {name:"Rewindrive",category:"Movilidad",description:"Convierte tu iPhone en una dashcam y conserva los momentos importantes de cada recorrido.",url:"https://rewindrive.com",store:"https://apps.apple.com/mx/app/rewindrive/id6839771265",color:"#F58B73",symbol:"◉",words:["Grabar","Guardar","Revivir"]},
  {name:"Apordia",category:"Finanzas",description:"Organiza gastos, proyectos y balances compartidos de forma sencilla.",url:"https://apordia.com",store:"https://apps.apple.com/mx/app/apordia/id6832854103",color:"#79D2A1",symbol:"↗",words:["Gastos","Proyectos","Balances"]},
  {name:"Pulso Club",category:"Gestión deportiva",description:"Proyecto de gestión de clubes, academias y ligas deportivas.",url:"https://pulso-club-demostracion.netlify.app",color:"#B4DF76",symbol:"◎",words:["Equipos","Ligas","Clubes"]},
];

export default function ProductsSection(){
 return <section id="productos" className="section-padding relative">
  <style jsx>{`
   .visual{height:190px;position:relative;isolation:isolate;overflow:hidden;border-radius:16px;background:radial-gradient(ellipse at 75% 20%,var(--accent),#101c2d 68%);color:#fff}
   .orb{position:absolute;width:125px;height:125px;right:20px;top:24px;display:grid;place-items:center;border-radius:32px;background:#101c2dcc;border:1px solid #ffffff55;box-shadow:0 18px 48px #0005;font-size:68px;animation:float 5s ease-in-out infinite}
   .chips{position:absolute;bottom:20px;left:16px;display:flex;flex-direction:column;gap:7px;align-items:flex-start}
   .chips span{font-size:11px;padding:6px 10px;background:#101c2dd9;border:1px solid #ffffff33;border-radius:20px;animation:float 5s ease-in-out infinite}
   .chips span:nth-child(2){animation-delay:.3s}.chips span:nth-child(3){animation-delay:.6s}
   @keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-7px)}}
   @media(prefers-reduced-motion:reduce){.orb,.chips span{animation:none}}
  `}</style>
  <div className="max-w-6xl mx-auto">
   <ScrollReveal><div className="text-center mb-10"><span className="text-jecamavi-gold text-xs uppercase tracking-[0.35em]">Ecosistema Jecamavi</span><h2 className="heading-lg mt-4">Nuestros productos</h2><p className="body-text mt-3 max-w-2xl mx-auto">Aplicaciones y plataformas propias para organizar, viajar, trabajar y crecer.</p></div></ScrollReveal>
   <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
   {products.map(p=><article key={p.name} className="rounded-2xl border border-[var(--border-color)] bg-[var(--bg-secondary)] p-4 flex flex-col gap-4">
    <div className="visual" style={{"--accent":p.color} as React.CSSProperties} aria-hidden="true"><div className="orb">{p.symbol}</div><div className="chips">{p.words.map(w=><span key={w}>{w}</span>)}</div></div>
    <div className="text-xs uppercase tracking-widest text-jecamavi-gold">{p.category}</div><h3 className="font-heading text-xl">{p.name}</h3><p className="body-text text-sm flex-1">{p.description}</p>
    <div className="flex flex-wrap gap-3 text-sm">{p.url?<a className="font-semibold text-jecamavi-gold hover:underline" href={p.url} target="_blank" rel="noopener noreferrer">{p.name==="Pulso Club"?"Ver demostración":"Visitar producto"} ↗</a>:<span className="text-[var(--text-secondary)]">En desarrollo</span>}{p.store&&<a className="hover:underline" href={p.store} target="_blank" rel="noopener noreferrer">App Store ↗</a>}</div>
   </article>)}
   </div>
  </div>
 </section>;
}

