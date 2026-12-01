"use strict";
const data=window.BI_DATA;
const stop=new Set("a an the is are was were do does did we i me my to of for in on it and can you please show what which how".split(" "));
const get=id=>document.getElementById(id);
function el(tag,text,cls){const item=document.createElement(tag);if(text!==undefined)item.textContent=text;if(cls)item.className=cls;return item;}
function route(question){
  const words=(question.toLowerCase().match(/[a-z0-9]+/g)||[]).filter(w=>!stop.has(w));
  const v=Object.create(null);
  for(const word of words){if(Object.hasOwn(data.index.idf,word))v[word]=(v[word]||0)+data.index.idf[word];}
  const norm=Math.sqrt(Object.values(v).reduce((total,x)=>total+x*x,0));
  if(norm)for(const word of Object.keys(v))v[word]/=norm;
  let best=null,score=0;
  for(const doc of data.index.passages){let s=0;for(const [word,value] of Object.entries(v))s+=value*(Object.hasOwn(doc.vector,word)?doc.vector[word]:0);if(s>score){score=s;best=doc.id;}}
  if(!best||score<data.minimum_score)return {title:"Insufficient match",text:"Try a supported sales, region, category, margin or reporting question.",score};
  return {...data.results[best],score};
}
const overview=data.results.summary.rows[0];
const inr=value=>"₹"+value.toLocaleString("en-IN");
for(const [label,value] of [["Revenue",inr(overview.revenue)],["Gross profit",inr(overview.gross_profit)],["Gross margin",overview.margin_pct.toFixed(2)+"%"],["Orders",overview.orders]]){
 const card=el("div",undefined,"kpi");card.append(el("span",label),el("strong",value));get("kpis").append(card);
}
function ask(question){
 question=question.trim();
 if(!question)return;
 const container=get("messages"),response=route(question),card=el("div",undefined,"answer");
 container.append(el("div",question,"user-message"));
 card.append(el("h3",response.title));
 if(response.text)card.append(el("p",response.text));
 if(response.rows){
  const wrapper=el("div",undefined,"table-wrap"),table=el("table"),header=el("tr"),head=el("thead"),body=el("tbody");
  const keys=Object.keys(response.rows[0]);
  for(const key of keys)header.append(el("th",key.replaceAll("_"," ")));
  head.append(header);table.append(head);
  for(const row of response.rows){const tr=el("tr");for(const key of keys){const value=row[key];tr.append(el("td",typeof value==="number"?value.toLocaleString("en-IN"):value));}body.append(tr);}table.append(body);wrapper.append(table);card.append(wrapper);
  const details=el("details");details.append(el("summary","View SQL query"),el("pre",response.sql));card.append(details);
 }
 if(response.source)card.append(el("span","Source: "+response.source+" · Retrieval similarity "+response.score.toFixed(2),"source"));
 container.append(card);container.scrollTop=container.scrollHeight;
}
for(const suggestion of data.suggestions){const button=el("button",suggestion,"suggestion");button.type="button";button.addEventListener("click",()=>ask(suggestion));get("suggestions").append(button);}
get("question-form").addEventListener("submit",event=>{event.preventDefault();ask(get("question").value);get("question").value="";get("question").focus();});
