"use strict";
const $=id=>document.getElementById(id);
let reports=[];
const statusNames={completed:"Completado",running:"En ejecución",cancelled:"Cancelado",completed_with_errors:"Con errores",unknown:"Desconocido"};
const names={overview:"Centro de control",storage:"Almacenamiento",privacy:"Privacidad y familia",performance:"Rendimiento",reports:"Histórico de informes",crypto:"Laboratorio de criptografía"};
const metrics={
overview:["Archivos analizados","Grupos duplicados","SMS de prueba (recuento)","Accesos denegados (modelo)"],
storage:["Espacio total (bytes)","Espacio disponible (bytes)","Bytes recuperables","Grupos duplicados"],
privacy:["Accesos permitidos (modelo)","Accesos denegados (modelo)","SMS de prueba (recuento)","Escenarios familiares ficticios","Escenarios para revisión"],
performance:["CPU del proceso (ms)","Tiempo de cálculo (ms)","Entropía muestra fija (bits/byte)","Variantes aritméticas","Entradas por variante"]
};
const value=(r,k)=>r?.metrics?.[k];
const fmt=v=>typeof v==="number"&&Number.isFinite(v)?v.toLocaleString("es-ES",{maximumFractionDigits:2}):"Pendiente";
const el=(tag,text,cls)=>{const a=document.createElement(tag);if(text!==undefined)a.textContent=text;if(cls)a.className=cls;return a;};
function cards(id,r,keys){
 const target=$(id);target.replaceChildren();
 for(const key of keys){const a=el("article",undefined,"metric");a.append(el("small",key),el("strong",fmt(value(r,key))));target.append(a);}
}
function bars(id,items,max){
 const root=$(id);root.replaceChildren();
 if(!items.length){root.append(el("p","Sin mediciones disponibles."));return;}
 for(const [name,v] of items){
  const row=el("div",undefined,"bar");const label=el("label");label.append(el("span",name),el("span",fmt(v)));
  const progress=el("progress");progress.max=Math.max(max,1);progress.value=typeof v==="number"?Math.max(0,Math.min(v,progress.max)):0;progress.setAttribute("aria-label",name);row.append(label,progress);root.append(row);
 }
}
function history(){
 const body=$("history");body.replaceChildren();
 const filtered=reports.filter(r=>!$("filter").value||r.state===$("filter").value);
 for(const r of filtered){const line=el("tr");for(const v of [r.timestamp_utc||"Sin fecha",r.origin,statusNames[r.state]||"Desconocido",fmt(value(r,"Archivos analizados")),fmt(value(r,"CPU del proceso (ms)"))])line.append(el("td",v));body.append(line);}
 if(!filtered.length){const line=el("tr"),cell=el("td","No hay informes para este filtro.");cell.colSpan=5;line.append(cell);body.append(line);}
}
function render(){
 const r=reports[Number($("report").value)];
 for(const name of Object.keys(metrics))cards(name+"-cards",r,metrics[name]);
 $("progress").max=Math.max(1,r?.total_steps||0);
 $("progress").value=Math.min($("progress").max,r?.completed_steps||0);
 $("progress-label").textContent=r?`${fmt(r.completed_steps)} / ${fmt(r.total_steps)} pasos · ${statusNames[r.state]||"Desconocido"}`:"Sin informe";
 $("origin").textContent=r?`${r.origin} · ${r.timestamp_utc||"Sin fecha"}`:"Importa manualmente un JSON del laboratorio.";
 const allowed=value(r,"Accesos permitidos (modelo)"),denied=value(r,"Accesos denegados (modelo)");
 bars("privacy-bars",[["Permitidos",allowed],["Denegados",denied]],(allowed||0)+(denied||0));
 const pct=value(r,"Espacio utilizado (%)");
 $("storage-label").textContent=typeof pct==="number"?fmt(pct)+" % utilizado":"Sin medición";
 $("storage-progress").value=Math.min(100,pct||0);
 const times=reports.slice(0,10).filter(x=>typeof value(x,"Tiempo de cálculo (ms)")==="number").map(x=>[x.timestamp_utc||"Sin fecha",value(x,"Tiempo de cálculo (ms)")]);
 bars("time-bars",times,Math.max(1,...times.map(a=>a[1])));
 const recent=$("recent");recent.replaceChildren();
 for(const item of reports.slice(0,5)){const line=el("div",undefined,"recent-row");line.append(el("span",item.timestamp_utc||"Sin fecha"),el("span",statusNames[item.state]||"Desconocido"));recent.append(line);}
 if(!reports.length)recent.append(el("p","Sin informes."));
 history();
}
const cryptoLabels={iterations:"Iteraciones",plaintext_bytes:"Original (B)",ciphertext_and_tag_bytes:"Cifrado y etiqueta (B)",nonce_bytes:"Nonce (B)"};
const cryptoChecks={sha256_equal:"Integridad SHA-256",wrong_key_rejected:"Clave incorrecta rechazada",tamper_rejected:"Manipulación rechazada",different_aad_rejected:"AAD incorrecto rechazado",different_nonce_changes_ciphertext:"Nonces distintos"};
async function refreshCrypto(){
 const target=$("crypto-cards"); target.replaceChildren();
 const checks=$("crypto-checks"); checks.replaceChildren();
 try{
  const response=await fetch("/api/crypto",{cache:"no-store"});
  if(!response.ok)throw Error("HTTP");
  const data=await response.json();
  if(!data)throw Error("Sin medición");
  for(const [key,label] of Object.entries(cryptoLabels)){
   const a=el("article",undefined,"metric");a.append(el("small",label),el("strong",fmt(data.metrics[key])));target.append(a);
  }
  bars("entropy-bars",[["Original",data.metrics.entropy_plaintext_bits_per_byte],["Cifrado",data.metrics.entropy_ciphertext_bits_per_byte]],8);
  for(const [key,label] of Object.entries(cryptoChecks)){
   const row=el("div",undefined,"recent-row");row.append(el("span",label),el("span",data.checks[key]===true?"Superada":data.checks[key]===false?"Fallida":"Pendiente"));checks.append(row);
  }
  const times=$("crypto-times"); times.replaceChildren();
  for(const [key,label] of [["encrypt_median_ms","Mediana cifrado"],["decrypt_median_ms","Mediana descifrado"]]){
   const n=data.metrics[key];times.append(el("p",label+": "+(typeof n==="number"?n.toFixed(6)+" ms":"Pendiente")));
  }
 }catch(e){target.append(el("p","No hay resultado criptográfico válido. Ejecuta el experimento de escritorio."));$("entropy-bars").replaceChildren();$("crypto-times").replaceChildren();}
}
async function refresh(){
 $("refresh").disabled=true;
 try{
  const result=await Promise.all([fetch("/health",{cache:"no-store"}),fetch("/api/summary",{cache:"no-store"})]);
  if(result.some(r=>!r.ok))throw Error("HTTP");
  const [health,data]=await Promise.all(result.map(r=>r.json()));
  if(health.mode!=="local_read_only"||health.status!=="online"||!Array.isArray(data))throw Error("invalid");
  reports=data;const select=$("report");select.replaceChildren();
  reports.forEach((r,i)=>{const option=el("option",(r.timestamp_utc||"Sin fecha")+" · "+(statusNames[r.state]||"Desconocido"));option.value=i;select.append(option);});
  if(!reports.length)select.append(el("option","No hay informes"));
  select.disabled=!reports.length;$("count").textContent=reports.length+" informes";$("health").textContent="Portal local activo";$("error").textContent="";render();
 }catch(e){$("health").textContent="Sin conexión";$("error").textContent="No se pudo actualizar el portal. Los datos visibles pueden estar desactualizados.";}
 finally{await refreshCrypto();$("refresh").disabled=false;}
}
for(const button of document.querySelectorAll("nav button"))button.addEventListener("click",()=>{
 const tab=button.dataset.tab;for(const b of document.querySelectorAll("nav button"))b.removeAttribute("aria-current");button.setAttribute("aria-current","page");
 for(const section of document.querySelectorAll(".page"))section.hidden=section.id!==tab;$("page-title").textContent=names[tab];
});
$("refresh").addEventListener("click",refresh);$("report").addEventListener("change",render);$("filter").addEventListener("change",history);
refresh();
