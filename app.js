// app.js
const API_BASE = "http://127.0.0.1:8000"; // backend FastAPI
const generateBtn = document.getElementById("generateBtn");
const output = document.getElementById("output");
const modelTag = document.getElementById("modelTag");
const backendInfo = document.getElementById("backendInfo");
const assignmentRef = document.getElementById("assignmentRef");

const orbCanvas = document.getElementById("orbCanvas");
const ctx = orbCanvas.getContext("2d");

// Setup canvas full-screen
function resizeCanvas(){
  orbCanvas.width = window.innerWidth;
  orbCanvas.height = window.innerHeight;
}
resizeCanvas();
window.addEventListener("resize", resizeCanvas);

let orbs = [];
function random(min, max){ return Math.random()*(max-min)+min; }
function initOrbs(n=10){
  orbs = [];
  for(let i=0;i<n;i++){
    orbs.push({
      x: Math.random()*orbCanvas.width,
      y: Math.random()*orbCanvas.height,
      r: random(20, 120),
      vx: random(-0.1,0.1),
      vy: random(-0.1,0.1),
      color: i%2===0 ? "rgba(212,175,55,0.08)" : "rgba(123,75,255,0.05)",
      ang: random(0,Math.PI*2)
    });
  }
}
initOrbs(8);
function drawOrbs(){
  ctx.clearRect(0,0,orbCanvas.width, orbCanvas.height);
  orbs.forEach(o=>{
    o.x += Math.sin(o.ang)*0.2;
    o.y += Math.cos(o.ang)*0.2;
    o.ang += 0.002;
    let g = ctx.createRadialGradient(o.x, o.y, 0, o.x, o.y, o.r);
    g.addColorStop(0, o.color);
    g.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(o.x, o.y, o.r, 0, Math.PI*2);
    ctx.fill();
  });
  requestAnimationFrame(drawOrbs);
}
drawOrbs();

// Animation for unlocking levels (GSAP)
function unlockLevelsSequential(){
  const cards = document.querySelectorAll('.level-card');
  gsap.to(cards, {
    duration: 0.7, 
    y: -8,
    boxShadow: "0 10px 30px rgba(0,0,0,0.6)",
    stagger: 0.2,
    ease: "power2.out",
    onStart: ()=>cards.forEach(c=>c.classList.add('unlock')),
    onComplete: ()=>gsap.to(cards,{duration:0.4, y:0, repeat:1, yoyo:true, stagger:0.12})
  });
}

// Utility to create safe text HTML
function safeHTML(s){ return s.replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll("\n","<br/>"); }

// Render structured result into the page (clean UI — no JSON)
function renderResult(data){
  output.innerHTML = ""; // clear
  const d = data;

  // Title block
  const titleBlock = document.createElement('div');
  titleBlock.innerHTML = `
    <h2 class="text-3xl font-playfair">${safeHTML(d.title)}</h2>
    <p class="text-gray-400 mt-2">${safeHTML(d.hook)}</p>
  `;
  output.appendChild(titleBlock);

  // Level 1: Hook & Outline
  const level1 = document.createElement('section');
  level1.innerHTML = `<h3 class="text-xl text-[#D4AF37] mt-6">Level 1 — Hook & Outline</h3>`;
  const ul = document.createElement('ul');
  ul.className = "mt-2 list-disc list-inside text-gray-200";
  d.outline.forEach(it=>{
    const li = document.createElement('li'); li.textContent = it; ul.appendChild(li);
  });
  level1.appendChild(ul);
  output.appendChild(level1);

  // Level 3: Body
  const level3 = document.createElement('section');
  level3.innerHTML = `<h3 class="text-xl text-white mt-6">Level 3 — Full Body</h3>
    <div class="mt-3 text-gray-200">${safeHTML(d.body)}</div>`;
  output.appendChild(level3);

  // Level 4: Design Pack
  const level4 = document.createElement('section');
  level4.innerHTML = `<h3 class="text-xl text-[#D4AF37] mt-6">Level 4 — Design Pack</h3>
    <div class="mt-3 grid grid-cols-2 gap-4">
      <div class="pretty-block">
        <strong>Fonts</strong><br/>${d.design_pack.fonts ? d.design_pack.fonts.join(", ") : "Playfair, Inter"}
      </div>
      <div class="pretty-block">
        <strong>Colors</strong><br/>${d.design_pack.colors ? JSON.stringify(d.design_pack.colors) : JSON.stringify({"primary":"#D4AF37","accent":"#7B4BFF","bg":"#0D0D12"})}
      </div>
    </div>
  `;
  output.appendChild(level4);

  // Level 5: Strategy & Scores
  const level5 = document.createElement('section');
  level5.innerHTML = `<h3 class="text-xl text-white mt-6">Level 5 — Strategy & Quality</h3>
     <div class="mt-3 grid grid-cols-2 gap-4">
       <div class="pretty-block">
         <strong>Readability</strong><br/>
         ${JSON.stringify(d.readability, null, 2)}
       </div>
       <div class="pretty-block">
         <strong>Originality</strong><br/>
         ${d.originality_pct}% (higher is better)
       </div>
     </div>
  `;
  output.appendChild(level5);

  // Exports
  const exportSection = document.createElement('section');
  exportSection.innerHTML = `<div class="mt-6 flex gap-3"><button id="dlTxt" class="py-2 px-4 rounded bg-[#111]">Download TXT</button><button id="dlMd" class="py-2 px-4 rounded bg-[#111]">Download Markdown</button></div>`;
  output.appendChild(exportSection);

  // Wire downloads
  document.getElementById('dlTxt').addEventListener('click', ()=>{
    const blob = new Blob([d.title + "\n\n" + d.hook + "\n\n" + d.body], {type:'text/plain'});
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = `${d.title.replace(/\s+/g,'_')}.txt`; a.click();
  });
  document.getElementById('dlMd').addEventListener('click', ()=>{
    let md = `# ${d.title}\n\n${d.hook}\n\n## Outline\n`;
    d.outline.forEach(i => md += `- ${i}\n`);
    md += `\n## Body\n${d.body}\n`;
    const blob = new Blob([md], {type:'text/markdown'});
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = `${d.title.replace(/\s+/g,'_')}.md`; a.click();
  });

  // Trigger level unlock animation
  unlockLevelsSequential();
}

// Generate button handler
generateBtn.addEventListener('click', async ()=>{
  generateBtn.disabled = true;
  generateBtn.textContent = "Generating...";
  output.innerHTML = `<div class="text-gray-400">Working — contacting backend...</div>`;

  const topic = document.getElementById('topic').value;
  const tone = document.getElementById('tone').value;
  const length = document.getElementById('length').value;
  const audience = document.getElementById('audience').value;
  const keywords = document.getElementById('keywords').value;
  const variant = document.querySelector('input[name="variant"]:checked').value;

  try{
    const payload = {topic, tone, length, target_audience: audience, keywords, variant, force_local_fallback:false};
    const resp = await fetch(API_BASE + "/generate", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify(payload)
    });
    const j = await resp.json();
    if(j.status === "ok" && j.data){
      // Model tag & backend info
      modelTag.textContent = j.data.meta && j.data.meta.generator ? j.data.meta.generator : (j.source || "groq");
      backendInfo.textContent = j.source || "groq";
      renderResult(j.data);
    } else {
      output.innerHTML = `<div class="text-red-400">Error generating: ${j.detail || JSON.stringify(j)}</div>`;
    }
  } catch(e){
    // if backend unreachable, fallback to requesting generation with local fallback flag (force_local_fallback)
    try {
      const payload2 = {topic, tone, length, target_audience: audience, keywords, variant, force_local_fallback:true};
      const resp2 = await fetch(API_BASE + "/generate", {
        method: "POST", headers: {"Content-Type":"application/json"}, body: JSON.stringify(payload2)
      });
      const jj = await resp2.json();
      if(jj.status === "ok"){
        modelTag.textContent = jj.data.meta && jj.data.meta.generator ? jj.data.meta.generator : "local-fallback";
        backendInfo.textContent = "local-fallback";
        renderResult(jj.data);
      } else {
        output.innerHTML = `<div class="text-red-400">Fallback error: ${JSON.stringify(jj)}</div>`;
      }
    } catch(err){
      output.innerHTML = `<div class="text-red-400">Network error: ${err.toString()}</div>`;
    }
  } finally {
    generateBtn.disabled = false;
    generateBtn.textContent = "🚀 Generate & Level Up";
  }
});

// initial ping to backend to update assignment path visibility
fetch(API_BASE + "/ping").then(r=>r.json()).then(j=>{
  if(j && j.groq_available){ backendInfo.textContent = "groq"; modelTag.textContent = "Groq-enabled"; }
  assignmentRef.textContent = j && j.assignment_file ? j.assignment_file : "/mnt/data/Capstone Project Requirements Document for BCA 5th Sem.pdf";
}).catch(()=>{ /* ignore */ });

