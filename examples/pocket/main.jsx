import React, {useState} from "react";
import {createRoot} from "react-dom/client";
import release from "./release.json";

const items=[
  ["Cloud hosting","Infrastructure",3400,"Dec 14"],
  ["Studio rent","Workspace",2600,"Dec 12"],
  ["Team rail passes","Travel",1450,"Dec 09"],
  ["Design tools","Software",970,"Dec 06"]
];
const total=items.reduce((sum,row)=>sum+row[2],0);
const usd=n=>"$"+n.toLocaleString("en-US");

function Activity(){
  return <><h1>Recent transactions</h1><p>Trace every card payment to its category.</p>
    <section><div className="row muted"><span>Merchant</span><span>Category</span><span>Date</span><span>Amount</span></div>
    {items.map(([merchant,cat,amount,date],i)=><div key={cat} className="row">
      <strong><i>{i+1}</i>{merchant}</strong><span>{cat}</span><span>{date}</span><b>{usd(amount)}</b></div>)}</section></>;
}
function Report(){
  return <><h1>Spending by category</h1><p>See where the team spends the most this month.</p>
    <section className="report"><div className="ring"><div>December<b>{usd(total)}</b></div></div>
    <div className="list">{items.map(([,cat,amount],i)=><div key={cat}><strong>{cat}</strong><b>{usd(amount)}</b>
      <div className="track"><div style={{width:100*amount/total+"%",background:["#276d61","#9dd2b3","#edaa64","#b3aff4"][i]}}/></div></div>)}</div></section></>;
}
function Budget(){
  return <><h1>Monthly budget</h1><p>Check remaining headroom before approving the next purchase.</p>
    <section className="budget"><small>AVAILABLE TO SPEND</small><h2>{usd(12000-total)}</h2>
      <div className="meter"><div style={{width:100*total/12000+"%"}}/></div>
      <strong>{usd(total)} used</strong><b>$12,000 limit</b></section></>;
}
function Home(){
  return <><h1>December overview</h1><p>One place for every company card.</p>
    <section className="home"><div><small>TEAM SPEND</small><h2>{usd(total)}</h2><span>4 card payments this month</span></div>
      <div className="bars">{[32,44,29,65,50,77,68,93].map((v,i)=><div key={i} style={{height:v+"%"}}/>)}</div></section></>;
}
function App(){
  const [page,setPage]=useState("Overview");
  const pages={"Overview":Home,"Transactions":Activity,[release.reports]:Report};
  if(release.budgets) pages["Budgets"]=Budget;
  const View=pages[page];
  return <><aside><h3>◈ Pocket</h3><small>WORKSPACE</small>
    <nav>{Object.keys(pages).map(name=><button data-demo-safe="true" key={name}
      aria-current={page===name?"page":undefined} onClick={()=>setPage(name)}>{name}</button>)}</nav>
    <footer>Juniper Studio · {release.release}</footer></aside>
    <main><header>Juniper Studio　 /　 Finance <b>December 2026</b></header><View/></main></>;
}
createRoot(document.getElementById("root")).render(<App/>);
