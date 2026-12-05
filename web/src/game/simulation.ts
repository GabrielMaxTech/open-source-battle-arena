/** Browser adaptation of the existing KFM-derived combat, not a CNS interpreter.
 * Uses exported AIR frames/Clsn boxes and CNS normal values, fixed 60 Hz ticks.
 * KFM-derived data and behavior retain the original noncommercial notices.
 */
import { Action, Box, Controls, emptyControls, FighterId, Frame, Manifest, Move } from './types';
export type Phase = 'intro' | 'fight' | 'roundOver' | 'matchOver';
export interface Fighter {
  id: FighterId; x: number; y: number; vx: number; vy: number; facing: 1|-1;
  life: number; ki: number; wins: number; action: number; age: number;
  frame: number; frameAge: number; stun: number; connected: boolean; fired: boolean;
  input: Controls; previous: Controls; qcf: number; qcfAt: number;
}
export interface Projectile {owner: number; x:number; y:number; facing:1|-1; age:number; alive:boolean;}
export interface Effect {x:number;y:number;age:number;blocked:boolean;owner:number;}
export interface GameEvent {type:'swing'|'hit'|'guard'|'beam'|'round'|'ko';owner:number;}
export const WORLD = {width:480,height:300,floor:250,left:24,right:456};
export function overlap(a:Box,b:Box): boolean {return a[0]<=b[2] && a[2]>=b[0] && a[1]<=b[3] && a[3]>=b[1];}
export function worldBox(box:Box,f:Fighter):Box {
  const a=f.x+box[0]*f.facing,b=f.x+box[2]*f.facing;
  return [Math.min(a,b),f.y+box[1],Math.max(a,b),f.y+box[3]];
}
export class Battle {
  fighters:[Fighter,Fighter]; projectiles:Projectile[]=[]; effects:Effect[]=[]; events:GameEvent[]=[];
  phase:Phase='intro'; phaseAge=0; tick=0; remaining=99*60; round=1;
  winner:number|null=null; roundWinner:number|null=null; freeze=0; private seed=0x12345678; private cpuInput=emptyControls();
  constructor(public data:Manifest,p1:FighterId,p2:FighterId,public cpu=false) {
    this.fighters=[this.create(p1,170,1),this.create(p2,310,-1)];
  }
  private create(id:FighterId,x:number,facing:1|-1):Fighter {
    return {id,x,y:0,vx:0,vy:0,facing,life:1000,ki:this.data.combat.initial_ki,wins:0,
      action:0,age:0,frame:0,frameAge:0,stun:0,connected:false,fired:false,
      input:emptyControls(),previous:emptyControls(),qcf:0,qcfAt:0};
  }
  action(f:Fighter):Action {return this.data.fighters[f.id].actions[f.action] ?? this.data.fighters[f.id].actions[0];}
  frame(f:Fighter):Frame {const a=this.action(f);return a.frames[Math.min(f.frame,a.frames.length-1)];}
  change(f:Fighter,action:number):void {
    if(f.action===action) return;
    f.action=action;f.age=0;f.frame=0;f.frameAge=0;f.connected=false;f.fired=false;
  }
  duration(f:Fighter):number {return this.action(f).frames.reduce((n,a)=>n+(a.ticks<0?1:a.ticks),0);}
  private animate(f:Fighter):void {
    f.age++;const a=this.action(f),frame=this.frame(f);
    if(frame.ticks<0) return;
    if(++f.frameAge>=Math.max(1,frame.ticks)) {
      f.frameAge=0;f.frame++;
      if(f.frame>=a.frames.length) {
        const attack=!!this.data.fighters[f.id].moves[f.action];
        if(attack) {this.change(f,f.y<0?41:0);return;}
        if(f.action===5100||f.action===5110) f.frame=a.frames.length-1;
        else f.frame=Math.min(a.loop,a.frames.length-1);
      }
    }
  }
  private random():number {this.seed^=this.seed<<13;this.seed^=this.seed>>>17;this.seed^=this.seed<<5;return (this.seed>>>0)/4294967296;}
  private ai():Controls {
    const f=this.fighters[1],other=this.fighters[0],distance=Math.abs(f.x-other.x);
    const out=emptyControls(),toward=f.x<other.x?'right':'left',away=toward==='right'?'left':'right';
    if(this.tick%14!==0) return {...this.cpuInput,lightPunch:false,heavyPunch:false,lightKick:this.cpuInput.lightKick&&this.cpuInput.heavyKick,heavyKick:this.cpuInput.lightKick&&this.cpuInput.heavyKick,special:false,up:false};
    const roll=this.random();
    if(distance>65) {
      if(f.ki>=1000&&roll<.5) out.special=true;
      else if(distance>160&&roll<.35) out.lightKick=out.heavyKick=true;
      else out[toward]=true;
    } else if(this.data.fighters[other.id].moves[other.action]&&roll<.45) {out[away]=true;out.down=other.action>=400&&other.action<500;}
    else if(roll<.12) {out.up=true;out[toward]=true;}
    else if(roll<.3) out[away]=true;
    else {out.down=roll>.85;out[(['lightPunch','heavyPunch','lightKick','heavyKick'] as const)[Math.floor(this.random()*4)]]=true;}
    this.cpuInput=out;return out;
  }
  private rising(f:Fighter,key:keyof Controls):boolean {return f.input[key]&&!f.previous[key];}
  private motion(f:Fighter):boolean {
    const forward=f.facing===1?f.input.right:f.input.left,back=f.facing===1?f.input.left:f.input.right;
    if(this.tick-f.qcfAt>24) f.qcf=0;
    if(f.input.down&&!forward&&!back) {f.qcf=1;f.qcfAt=this.tick;}
    else if(f.qcf===1&&f.input.down&&forward&&!back) {f.qcf=2;f.qcfAt=this.tick;}
    else if(f.qcf===2&&!f.input.down&&forward&&!back) {f.qcf=3;f.qcfAt=this.tick;}
    return f.qcf===3&&this.rising(f,'heavyPunch')||this.rising(f,'special');
  }
  private control(f:Fighter,index:number):void {
    const input=f.input,special=this.motion(f),move=this.data.fighters[f.id].moves[f.action];
    if(f.stun>0||f.life<=0) return;
    if(f.action===7100) {
      const spec=this.data.combat[f.id];
      if(f.age>=spec.startup&&!f.fired) {
        f.fired=true;this.projectiles.push({owner:index,x:f.x+35*f.facing,y:f.y-55,facing:f.facing,age:0,alive:true});
        this.events.push({type:'beam',owner:index});
      }
      if(f.age>=spec.startup+spec.recovery) this.change(f,0);
      return;
    }
    if(move) return;
    if(special&&f.y===0&&f.ki>=1000&&!this.projectiles.some(p=>p.alive&&p.owner===index)) {
      this.change(f,7100);f.ki-=1000;f.qcf=0;f.vx=0;return;
    }
    if(input.lightKick&&input.heavyKick&&f.y===0) {
      this.change(f,7000);f.ki=Math.min(3000,f.ki+this.data.combat.charge_per_tick);f.vx=0;return;
    }
    if(f.action===7000) this.change(f,0);
    const normals=['lightPunch','heavyPunch','lightKick','heavyKick'] as const;
    for(let k=0;k<normals.length;k++) {
      if(this.rising(f,normals[k])) {
        const action=[200,210,230,240][k]+(f.y<0?400:input.down?200:0);
        this.change(f,action);if(f.y===0) f.vx=0;
        this.events.push({type:'swing',owner:index});return;
      }
    }
    const direction=Number(input.right)-Number(input.left);
    if(f.y<0) return;
    if(this.rising(f,'up')) {
      f.vy=-8.4;f.vx=direction*2.5;f.y=-.01;
      this.change(f,direction===0?41:direction===f.facing?42:43);return;
    }
    if(input.down) {f.vx=0;this.change(f,11);return;}
    f.vx=direction*(direction===f.facing?2.8:2.5);
    this.change(f,direction===0?0:direction===f.facing?20:21);
  }
  private canGuard(target:Fighter,guard:string):boolean {
    if(target.stun>0&&![150,152,154].includes(target.action)) return false;
    if(this.data.fighters[target.id].moves[target.action]||[7000,7100].includes(target.action)) return false;
    const back=target.facing===1?target.input.left:target.input.right;
    const forward=target.facing===1?target.input.right:target.input.left;
    return back&&!forward&&(target.y<0?guard.includes('A'):target.input.down?guard.includes('L')||guard.includes('M'):guard.includes('H')||guard.includes('M'));
  }
  private resolveHit(owner:number,targetIndex:number,move:Move,projectile=false):void {
    const attacker=this.fighters[owner],target=this.fighters[targetIndex],blocked=this.canGuard(target,move.guard);
    target.life=Math.max(0,target.life-(blocked?0:move.damage));
    target.stun=blocked?12:move.stun;target.vx=attacker.facing*(blocked?2:move.push);
    this.change(target,blocked?(target.y<0?154:target.input.down?152:150):target.life===0?5100:target.y<0?5020:5000);
    this.effects.push({x:target.x-attacker.facing*10,y:target.y-55,age:0,blocked,owner});
    this.events.push({type:blocked?'guard':'hit',owner});
    this.freeze=Math.max(this.freeze,projectile?(blocked?8:10):move.pause);
    if(target.life===0) {target.vy=-3;this.events.push({type:'ko',owner});}
  }
  private contacts():void {
    // Snapshot both normal contacts first so simultaneous hits can trade.
    const hits:{owner:number;move:Move}[]=[];
    for(let i=0;i<2;i++) {
      const f=this.fighters[i],other=this.fighters[1-i],move=this.data.fighters[f.id].moves[f.action];
      if(!move||f.connected||f.stun||other.life<=0) continue;
      if(this.frame(f).hit.some(a=>this.frame(other).hurt.some(b=>overlap(worldBox(a,f),worldBox(b,other))))) {
        f.connected=true;hits.push({owner:i,move});
      }
    }
    for(const hit of hits) this.resolveHit(hit.owner,1-hit.owner,hit.move);
    for(const p of this.projectiles) {
      if(!p.alive) continue;
      const other=this.fighters[1-p.owner],f=this.fighters[p.owner];
      const frame=this.data.fighters[f.id].actions[7110].frames[Math.floor(p.age/3)%2];
      const pseudo={...f,x:p.x,y:p.y,facing:p.facing};
      if(other.life>0&&frame.hit.some(a=>this.frame(other).hurt.some(b=>overlap(worldBox(a,pseudo),worldBox(b,other))))) {
        p.alive=false;const spec=this.data.combat[f.id];
        this.resolveHit(p.owner,1-p.owner,{damage:spec.damage,stun:24,push:6,pause:10,guard:'MA'},true);
      }
    }
    for(let i=0;i<this.projectiles.length;i++) for(let j=i+1;j<this.projectiles.length;j++) {
      const a=this.projectiles[i],b=this.projectiles[j];
      if(a.alive&&b.alive&&a.owner!==b.owner&&Math.abs(a.x-b.x)<48&&Math.abs(a.y-b.y)<18) {a.alive=b.alive=false;this.effects.push({x:(a.x+b.x)/2,y:a.y,age:0,blocked:false,owner:a.owner});}
    }
  }
  private endRound():void {
    if(this.phase!=='fight') return;
    const [a,b]=this.fighters;
    this.roundWinner=a.life===b.life?null:a.life>b.life?0:1;
    if(this.roundWinner!==null) this.fighters[this.roundWinner].wins++;
    this.phase='roundOver';this.phaseAge=0;
    this.projectiles=[];
    if(this.roundWinner!==null) this.change(this.fighters[this.roundWinner],181);
  }
  private nextRound():void {
    const [a,b]=this.fighters;this.round++;
    this.fighters=[{...this.create(a.id,170,1),wins:a.wins},{...this.create(b.id,310,-1),wins:b.wins}];
    this.remaining=99*60;this.projectiles=[];this.effects=[];this.freeze=0;this.phase='intro';this.phaseAge=0;
  }
  step(inputs:[Controls,Controls]):void {
    this.events=[];
    if(this.phase==='matchOver') return;
    this.tick++;this.phaseAge++;
    for(let i=0;i<2;i++) this.fighters[i].input={...inputs[i]};
    if(this.cpu&&this.phase==='fight') this.fighters[1].input=this.ai();
    if(this.freeze>0) {this.freeze--;this.remember();return;}
    if(this.phase==='intro') {
      for(const f of this.fighters) this.animate(f);
      if(this.phaseAge>=120) {this.phase='fight';this.phaseAge=0;this.events.push({type:'round',owner:0});}
      this.remember();return;
    }
    if(this.phase==='roundOver') {
      for(const f of this.fighters) {this.physics(f);this.animate(f);}
      if(this.phaseAge>=150) {
        const winner=this.fighters.findIndex(f=>f.wins>=2);
        if(winner>=0) {this.winner=winner;this.phase='matchOver';}
        else this.nextRound();
      }
      this.remember();return;
    }
    this.remaining--;
    for(let i=0;i<2;i++) {
      const f=this.fighters[i],other=this.fighters[1-i];
      if(!this.data.fighters[f.id].moves[f.action]&&f.action!==7100&&f.stun===0) f.facing=f.x<=other.x?1:-1;
      if(f.stun>0) {f.stun--;if(f.stun===0&&f.life>0) this.change(f,f.y<0?41:0);}
      this.control(f,i);this.physics(f);
    }
    this.pushApart();
    for(const p of this.projectiles) {p.x+=p.facing*this.data.combat[this.fighters[p.owner].id].speed;p.age++;if(p.age>90||p.x<-60||p.x>540) p.alive=false;}
    this.contacts();
    this.projectiles=this.projectiles.filter(p=>p.alive);
    for(const f of this.fighters) this.animate(f);
    for(const e of this.effects) e.age++;this.effects=this.effects.filter(e=>e.age<16);
    if(this.fighters.some(f=>f.life<=0)||this.remaining<=0) this.endRound();
    this.remember();
  }
  private physics(f:Fighter):void {
    f.x=Math.max(WORLD.left,Math.min(WORLD.right,f.x+f.vx));
    if(f.y<0||f.vy!==0) {f.vy+=.44;f.y+=f.vy;if(f.y>=0) {f.y=0;f.vy=0;f.vx=0;if(f.life>0&&f.stun===0) this.change(f,0);else if(f.life===0) this.change(f,5110);}}
    if(f.stun>0||this.phase==='roundOver') f.vx*=.85;
  }
  private pushApart():void {
    const [a,b]=this.fighters;
    if(Math.abs(a.y-b.y)>60) return;
    const distance=Math.abs(a.x-b.x),gap=30-distance;
    if(gap>0) {
      const sign=a.x<=b.x?1:-1;
      a.x=Math.max(WORLD.left,Math.min(WORLD.right,a.x-gap*.5*sign));
      b.x=Math.max(WORLD.left,Math.min(WORLD.right,b.x+gap*.5*sign));
    }
  }
  private remember():void {for(const f of this.fighters) f.previous={...f.input};}
}
