import React, {useState} from "react";
import {createRoot} from "react-dom/client";

function Board() {
  const [tasks,setTasks] = useState(["Design review","Invite beta testers"]);
  const [done,setDone] = useState(["Publish roadmap"]);
  const [name,setName] = useState("");
  function add(event) {
    event.preventDefault();
    if (name.trim() && !tasks.includes(name.trim())) setTasks([...tasks,name.trim()]);
    setName("");
  }
  return <>
    <header><b>◉ Orbit</b><span>Workspace　 /　 Product</span><strong>JD</strong></header>
    <main>
      <section><small>PRODUCT　 /　 SPRINT 04</small><h1>Launch board</h1>
        <div>{done.length} of {tasks.length+done.length} complete</div>
        <progress value={done.length} max={tasks.length+done.length}/></section>
      <form onSubmit={add}><input aria-label="Task name" placeholder="What needs to happen next?" value={name} onChange={e=>setName(e.target.value)}/><button>Add task</button></form>
      <article><div><h3>To do　 {tasks.length}</h3>
        {tasks.map(t=><button key={t} aria-label={"Complete "+t} onClick={()=>{
          setTasks(tasks.filter(item=>item!==t)); setDone([...done,t]);
        }}>○　{t}</button>)}</div>
        <div><h3>Completed　 {done.length}</h3>{done.map(t=><p key={t}>✓　{t}</p>)}</div></article>
    </main>
  </>;
}
createRoot(document.getElementById("root")).render(<Board/>);
