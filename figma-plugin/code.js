// Original ME= Card News Studio plugin core; no third-party dependencies.
const PALETTES={editorial:{bg:"FCFAF5",fg:"333136",accent:"F02C41",muted:"706B70"},minimal:{bg:"FFFFFF",fg:"333136",accent:"43546C",muted:"656565"},soft:{bg:"FFF4F6",fg:"39242A",accent:"B92A4A",muted:"69464F"}};
const KINDS=["hook","context","insight","example","checklist","cta"];
const FONT_PAIRS={display:{family:"Black Han Sans",style:"Regular"},headline:{family:"Hahmlet",style:"Bold"},body:{family:"IBM Plex Sans KR",style:"Regular"}};
function validateStory(raw){
 if(!raw||typeof raw!=="object"||Array.isArray(raw))throw Error("JSON object required");
 function str(v,name,max,required=true){if(typeof v!=="string"||v.length>max||(required&&!v.trim()))throw Error(name+" length invalid");return v.trim();}
 const theme=raw.theme||"editorial";if(!Object.prototype.hasOwnProperty.call(PALETTES,theme))throw Error("Unknown theme");
 const accent=raw.accent==null?PALETTES[theme].accent:str(raw.accent,"accent",7).replace(/^#/,"");
 if(!/^[0-9a-f]{6}$/i.test(accent))throw Error("Accent must be a six-digit hex color");
 if(!Array.isArray(raw.slides)||raw.slides.length<3||raw.slides.length>10)throw Error("3–10 slides required");
 const slides=raw.slides.map((s,i)=>{if(!s||!KINDS.includes(s.kind))throw Error("Invalid slide kind "+(i+1));return {kind:s.kind,headline:str(s.headline,"headline",90),body:str(s.body||"","body",280,false),source:str(s.source||"","source",150,false),highlight:str(s.highlight||"","highlight",24,false)};});
 if(slides[0].kind!=="hook"||slides[slides.length-1].kind!=="cta")throw Error("First slide must be hook; last must be CTA");
 return {brand:str(raw.brand||"YOUR BRAND","brand",32),theme,accent,slides};
}
function rgb(h){return {r:parseInt(h.slice(0,2),16)/255,g:parseInt(h.slice(2,4),16)/255,b:parseInt(h.slice(4,6),16)/255};}
function contrastInk(h){const c=rgb(h);const lin=v=>v<=0.04045?v/12.92:Math.pow((v+0.055)/1.055,2.4);const l=0.2126*lin(c.r)+0.7152*lin(c.g)+0.0722*lin(c.b);return l>0.179?"171717":"FFFFFF";}
async function renderStory(api,raw){
 const story=validateStory(raw);const p={...PALETTES[story.theme],accent:story.accent};const created=[];
 const paint=h=>[{type:"SOLID",color:rgb(h)}];
 const available=await api.listAvailableFontsAsync();const fonts=Object.values(FONT_PAIRS);
 for(const f of fonts){if(!available.some(x=>x.fontName.family===f.family&&x.fontName.style===f.style))throw Error("Install required font: "+f.family+" "+f.style);}
 await Promise.all(fonts.map(f=>api.loadFontAsync(f)));
 const edge=api.currentPage.children.reduce((x,n)=>Math.max(x,n.x+n.width),0);
 const frames=[];
 function label(frame,name,value,font,size,color,x,y,w,lh,maxHeight){
  const n=api.createText();frame.appendChild(n);n.name=name;n.fontName=font;n.fontSize=size;n.characters=value;n.fills=paint(color);n.lineHeight={unit:"PERCENT",value:lh};n.textAutoResize="HEIGHT";n.resize(w,n.height);n.x=x;n.y=y;
  while(n.height>maxHeight&&n.fontSize>24){n.fontSize=Math.max(24,n.fontSize-2);}
  if(n.height>maxHeight)throw Error(name+" is too long; shorten slide text");return n;
 }
 function rule(frame,x,y,w,h,color){const n=api.createRectangle();frame.appendChild(n);n.resize(w,h);n.x=x;n.y=y;n.fills=paint(color);return n;}
 try{
  for(let i=0;i<story.slides.length;i++){
   const s=story.slides[i],cover=i===0||i===story.slides.length-1,fg=cover?contrastInk(p.accent):p.fg,accent=cover?fg:p.accent;
   const f=api.createFrame();created.push(f);f.name=String(i+1).padStart(2,"0")+" / "+s.kind.toUpperCase();f.resize(1080,1350);f.x=edge+120+(i%3)*1128;f.y=120+Math.floor(i/3)*1398;f.fills=paint(cover?p.accent:p.bg);f.clipsContent=true;
   label(f,"Brand",story.brand,FONT_PAIRS.headline,32,fg,80,64,920,120,68);rule(f,80,145,920,2,fg);
   label(f,"Section",s.kind.toUpperCase(),FONT_PAIRS.body,28,accent,80,185,920,120,50);
   label(f,"Headline",s.headline,cover?FONT_PAIRS.display:FONT_PAIRS.headline,cover?100:84,fg,80,280,920,120,340);
   label(f,"Body",s.body,FONT_PAIRS.body,42,fg,80,650,920,145,s.highlight?240:430);
   if(s.highlight){rule(f,80,920,920,150,cover?fg:"E9EAED");label(f,"Highlight",s.highlight,FONT_PAIRS.headline,68,cover?p.accent:p.fg,110,950,860,120,96);}
   label(f,"Source",s.source,FONT_PAIRS.body,27,fg,80,1120,920,125,100);rule(f,80,1240,920,2,fg);
   label(f,"Index",String(i+1).padStart(2,"0")+" / "+String(story.slides.length).padStart(2,"0"),FONT_PAIRS.body,25,fg,80,1270,920,120,55);
   frames.push(f);
  }
  return frames;
 }catch(e){for(const f of created)f.remove();throw e;}
}
if(typeof module!=="undefined"&&module.exports)module.exports={validateStory,contrastInk,renderStory};

if(typeof figma!=="undefined"){
 figma.showUI(__html__,{width:420,height:470});let busy=false;
 figma.ui.onmessage=async msg=>{if(!msg||msg.type!=="generate"||busy)return;busy=true;try{const frames=await renderStory(figma,msg.data);figma.currentPage.selection=frames;figma.viewport.scrollAndZoomIntoView(frames);figma.ui.postMessage({type:"result",message:frames.length+" cards created"});}catch(e){figma.ui.postMessage({type:"result",message:String(e.message||e)});}finally{busy=false;}};
}
