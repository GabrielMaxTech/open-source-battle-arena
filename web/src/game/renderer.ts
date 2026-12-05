import { Assets } from './assets';
import { Battle, Fighter, WORLD } from './simulation';
import { COLORS, FighterId, Frame, Manifest, NAMES, SPECIALS } from './types';
export class Renderer {
  private ctx:CanvasRenderingContext2D;
  constructor(public canvas:HTMLCanvasElement,private assets:Assets,private data:Manifest) {
    this.ctx=canvas.getContext('2d')!;canvas.width=960;canvas.height=600;
  }
  private text(value:string,x:number,y:number,size=12,color='#fff',align:CanvasTextAlign='left'):void {
    const c=this.ctx;c.font=`bold ${size}px system-ui, sans-serif`;c.textAlign=align;
    c.lineWidth=3;c.strokeStyle='#14101e';c.strokeText(value,x,y);c.fillStyle=color;c.fillText(value,x,y);
  }
  sprite(id:FighterId,frame:Frame,x:number,y:number,facing:number,opacity=1):void {
    const sprite=this.data.fighters[id].sprites[frame.sprite];if(!sprite) return;
    const [page,sx,sy,w,h]=sprite.rect,image=this.assets.images.get(this.data.fighters[id].pages[page]);
    if(!image) return;
    const c=this.ctx;c.save();c.globalAlpha=opacity;c.translate(x+frame.offset[0]*facing,y+frame.offset[1]);
    c.scale(facing*(frame.flipX?-1:1),frame.flipY?-1:1);
    c.drawImage(image,sx,sy,w,h,-sprite.origin[0],-sprite.origin[1],w,h);c.restore();
  }
  draw(game:Battle,paused=false,debug=false):void {
    const c=this.ctx;c.setTransform(2,0,0,2,0,0);c.imageSmoothingEnabled=false;
    c.clearRect(0,0,WORLD.width,WORLD.height);
    c.drawImage(this.assets.images.get('arena-0.png')!,0,0,640,240,0,0,480,300);
    c.drawImage(this.assets.images.get('arena-1.png')!,0,244,480,56);
    const shade=c.createLinearGradient(0,0,0,80);shade.addColorStop(0,'#090912e8');shade.addColorStop(1,'#09091200');
    c.fillStyle=shade;c.fillRect(0,0,480,80);
    for(const f of game.fighters) {
      c.fillStyle='#08060d77';c.beginPath();c.ellipse(f.x,WORLD.floor+2,22,4,0,0,Math.PI*2);c.fill();
      if(f.action===7000) {
        const frames=this.data.fighters[f.id].actions[7020]?.frames;
        if(frames) this.sprite(f.id,frames[Math.floor(game.tick/4)%frames.length],f.x,WORLD.floor+f.y,f.facing,.65);
      }
    }
    for(const f of [...game.fighters].sort((a,b)=>a.action===7100?1:b.action===7100?-1:0)) {
      this.sprite(f.id,game.frame(f),f.x,WORLD.floor+f.y,f.facing);
      if(debug) this.boxes(game,f);
    }
    for(const p of game.projectiles) {
      const f=game.fighters[p.owner],frames=this.data.fighters[f.id].actions[7110].frames;
      this.sprite(f.id,frames[Math.floor(p.age/3)%frames.length],p.x,WORLD.floor+p.y,p.facing);
    }
    for(const effect of game.effects) {
      const size=14+effect.age*.6;c.save();c.translate(effect.x,WORLD.floor+effect.y);
      c.rotate(effect.age*.2);c.strokeStyle=effect.blocked?'#8cddff':'#ffe79b';c.globalAlpha=1-effect.age/16;c.lineWidth=2;
      for(let i=0;i<8;i++) {const angle=i*Math.PI/4;c.beginPath();c.moveTo(Math.cos(angle)*size*.3,Math.sin(angle)*size*.3);c.lineTo(Math.cos(angle)*size,Math.sin(angle)*size);c.stroke();}
      c.restore();
    }
    game.fighters.forEach((f,i)=>this.hud(f,i));
    this.text(String(Math.ceil(game.remaining/60)).padStart(2,'0'),240,32,23,'#ffdfae','center');
    this.text(`ROUND ${game.round}`,240,46,7,'#d4c3b6','center');
    if(game.phase==='intro') {
      this.banner(game.phaseAge<75?`ROUND ${game.round}`:'LUTE!',game.phaseAge<75?'Melhor de três':'');
    } else if(game.phase==='roundOver') {
      this.banner(game.fighters.some(f=>f.life===0)?'K.O.':game.remaining===0?'TEMPO ESGOTADO':'FIM DO ROUND',
        game.roundWinner===null?'Empate':`${NAMES[game.fighters[game.roundWinner].id]} vence o round`);
    } else if(game.phase==='matchOver') {
      this.banner(`${NAMES[game.fighters[game.winner!].id].toUpperCase()} VENCE!`,'Enter para revanche · Esc para seleção');
    }
    if(paused) {c.fillStyle='#090812b8';c.fillRect(0,0,480,300);this.banner('PAUSADO','Clique em continuar ou pressione Esc');}
  }
  private hud(f:Fighter,i:number):void {
    const c=this.ctx,x=i===0?18:280,w=182;
    this.text(NAMES[f.id].toUpperCase(),i===0?x:x+w,17,10,COLORS[f.id],i===0?'left':'right');
    c.fillStyle='#0c0a14';c.fillRect(x-2,23,w+4,15);
    c.fillStyle='#533436';c.fillRect(x,25,w,11);
    const life=w*f.life/1000;c.fillStyle=f.life<250?'#ef746c':'#f0bf71';c.fillRect(i===0?x:x+w-life,25,life,11);
    c.fillStyle='#161424';c.fillRect(x,41,w,4);
    c.fillStyle=COLORS[f.id];const ki=w*f.ki/3000;c.fillRect(i===0?x:x+w-ki,41,ki,4);
    c.strokeStyle='#090812';for(let j=1;j<3;j++){c.beginPath();c.moveTo(x+w*j/3,41);c.lineTo(x+w*j/3,45);c.stroke();}
    this.text(`${f.life} HP`,i===0?x:x+w,56,6,'#d8c8b8',i===0?'left':'right');
    this.text(`${Math.floor(f.ki)} KI`,i===0?x+w:x,56,6,COLORS[f.id],i===0?'right':'left');
    for(let j=0;j<2;j++){c.fillStyle=j<f.wins?'#ffcb75':'#60505e';c.beginPath();c.arc(i===0?x+5+j*12:x+w-5-j*12,65,3,0,Math.PI*2);c.fill();}
    if(f.action===7100) this.text(SPECIALS[f.id],i===0?18:462,84,8,COLORS[f.id],i===0?'left':'right');
  }
  private banner(main:string,sub:string):void {
    this.text(main,240,132,24,'#ffdfb0','center');if(sub) this.text(sub,240,150,9,'#fff3e0','center');
  }
  private boxes(game:Battle,f:Fighter):void {
    const c=this.ctx,frame=game.frame(f);
    for(const [boxes,color] of [[frame.hurt,'#5f9dff'],[frame.hit,'#ff5669']] as const) {
      c.strokeStyle=color;c.lineWidth=.6;
      for(const [l,t,r,b] of boxes) c.strokeRect(f.x+(f.facing===1?l:-r),WORLD.floor+f.y+t,r-l,b-t);
    }
  }
}
