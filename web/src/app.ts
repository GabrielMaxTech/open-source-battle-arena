import { Component, ElementRef, HostListener, OnDestroy, signal, ViewChild } from '@angular/core';
import { Assets } from './game/assets';
import { Renderer } from './game/renderer';
import { Battle } from './game/simulation';
import { CatalogEntry, Controls, emptyControls, FighterId, Manifest, NAMES, SPECIALS } from './game/types';

type Screen='menu'|'select'|'battle'|'options'|'credits';
const DEFAULT_KEYS:Record<string,keyof Controls>[]=[
  {ArrowLeft:'left',ArrowRight:'right',ArrowUp:'up',ArrowDown:'down',KeyA:'lightPunch',KeyS:'heavyPunch',KeyZ:'lightKick',KeyX:'heavyKick',KeyD:'special'},
  {KeyJ:'left',KeyL:'right',KeyI:'up',KeyK:'down',KeyR:'lightPunch',KeyT:'heavyPunch',KeyF:'lightKick',KeyG:'heavyKick',KeyY:'special'}
];
@Component({selector:'app-root',standalone:true,templateUrl:'./app.html'})
export class AppComponent implements OnDestroy {
  @ViewChild('arena') arena?:ElementRef<HTMLCanvasElement>;
  screen=signal<Screen>('menu');loading=signal(true);error=signal('');paused=signal(false);
  mode=signal<'single'|'local'>('single');page=signal(0);cursor=signal<[number,number]>([0,1]);
  selected=signal<[FighterId|null,FighterId|null]>([null,null]);notice=signal('');muted=signal(false);
  debug=signal(false);showControls=signal(false);data?:Manifest;game?:Battle;
  names=NAMES;specials=SPECIALS;portraits:Partial<Record<FighterId,string>>={};
  keys=signal<Record<string,keyof Controls>[]>(DEFAULT_KEYS.map(k=>({...k})));
  remapping=signal<{side:number;action:keyof Controls}|null>(null);
  actions:[keyof Controls,string][]=[['left','Esquerda'],['right','Direita'],['up','Pular'],['down','Agachar'],['lightPunch','Soco fraco'],['heavyPunch','Soco forte'],['lightKick','Chute fraco'],['heavyKick','Chute forte'],['special','Atalho do especial']];
  private assets=new Assets();private renderer?:Renderer;private inputs:[Controls,Controls]=[emptyControls(),emptyControls()];
  private pressed:[Controls,Controls]=[emptyControls(),emptyControls()];
  private raf=0;private last=0;private accumulator=0;private destroyed=false;private starting=false;
  constructor() {
    try {
      // Preserve the original storage keys so the rename keeps existing controls.
      const saved=JSON.parse(localStorage.getItem('dbz-web-controls-v1')??'null');
      if(Array.isArray(saved)&&saved.length===2&&saved.every(map=>map&&typeof map==='object'&&Object.entries(map).every(([code,action])=>/^(Key[A-Z]|Arrow(Left|Right|Up|Down)|Digit[0-9]|Space|Shift(Left|Right))$/.test(code)&&this.actions.some(([a])=>a===action)))) this.keys.set(saved);
      this.muted.set(localStorage.getItem('dbz-web-muted')==='true');this.assets.muted=this.muted();
    } catch { /* Defaults remain available when storage is disabled. */ }
    void this.load();
  }
  private async load():Promise<void> {
    try {
      this.data=await this.assets.load();
      for(const id of Object.keys(this.data.fighters) as FighterId[]) {
        const f=this.data.fighters[id],frame=f.actions[0].frames[0],sprite=f.sprites[frame.sprite];
        const [page,x,y,w,h]=sprite.rect,image=this.assets.images.get(f.pages[page])!;
        const canvas=document.createElement('canvas');canvas.width=220;canvas.height=220;const c=canvas.getContext('2d')!;
        c.imageSmoothingEnabled=false;const scale=Math.min(1.8,180/w,190/h);
        c.drawImage(image,x,y,w,h,(220-w*scale)/2,210-h*scale,w*scale,h*scale);this.portraits[id]=canvas.toDataURL();
      }
    } catch(e) {this.error.set(e instanceof Error?e.message:'Erro ao carregar o jogo.');}
    finally {this.loading.set(false);}
  }
  get entries():CatalogEntry[] {return this.data?.catalog.slice(this.page()*12,this.page()*12+12)??[];}
  get pages():number {return Math.ceil((this.data?.catalog.length??0)/12);}
  portrait(entry:CatalogEntry):string|undefined {return entry.fighter?this.portraits[entry.fighter]:undefined;}
  fighterName(side:number):string {const id=this.selected()[side];return id?NAMES[id]:'Escolha seu lutador';}
  chooseMode(mode:'single'|'local'):void {
    if(!this.data||this.loading()||this.starting) return;
    this.mode.set(mode);this.selected.set([null,null]);this.cursor.set([0,1]);this.page.set(0);this.notice.set('');this.screen.set('select');
    void this.assets.unlock(this.data).catch(()=>this.notice.set('Áudio indisponível neste navegador.'));
  }
  pageBy(delta:number):void {
    const page=(this.page()+delta+this.pages)%this.pages;this.page.set(page);
    this.cursor.set(this.cursor().map(index=>Math.min(page*12+index%12,this.data!.catalog.length-1)) as [number,number]);
  }
  choose(entry:CatalogEntry,side?:number):void {
    if(!entry.available||!entry.fighter) {this.notice.set(`${entry.name}: em breve`);this.assets.play('40,0');return;}
    const s=[...this.selected()] as [FighterId|null,FighterId|null];
    const target=side??(s[0]===null?0:1);
    if(this.mode()==='single') {s[0]=entry.fighter;s[1]=this.data!.opponents[entry.fighter];}
    else s[target]=entry.fighter;
    this.selected.set(s);this.notice.set('');this.assets.play('0,0');
  }
  clearSelection():void {this.selected.set([null,null]);this.notice.set('');}
  async start():Promise<void> {
    const [p1,p2]=this.selected();if(!p1||!p2||!this.data||this.starting) return;
    this.starting=true;
    try {
      await this.assets.unlock(this.data).catch(()=>undefined);
      this.stopLoop();this.game=new Battle(this.data,p1,p2,this.mode()==='single');
      this.release();this.paused.set(false);this.screen.set('battle');
      await new Promise<void>(resolve=>requestAnimationFrame(()=>resolve()));
      if(this.destroyed||!this.arena||this.screen()!=='battle') return;
      this.renderer=new Renderer(this.arena.nativeElement,this.assets,this.data);
      this.arena.nativeElement.focus();this.last=performance.now();this.accumulator=0;
      this.raf=requestAnimationFrame(t=>this.loop(t));
    } finally {this.starting=false;}
  }
  private loop(now:number):void {
    if(!this.game||!this.renderer||this.screen()!=='battle') return;
    const elapsed=Math.min(100,now-this.last);this.last=now;
    if(!this.paused()) {
      this.accumulator+=elapsed;
      while(this.accumulator>=1000/60) {
        // Retain keydown edges until a simulation tick samples them. A quick
        // tap may begin and end between two animation frames.
        const sampled=this.inputs.map((held,i)=>Object.fromEntries(
          (Object.keys(held) as (keyof Controls)[]).map(key=>[key,held[key]||this.pressed[i][key]])
        )) as unknown as [Controls,Controls];
        this.game.step(sampled);this.pressed=[emptyControls(),emptyControls()];this.accumulator-=1000/60;
        for(const event of this.game.events) this.assets.play(({swing:'0,0',hit:'5,0',guard:'6,0',beam:'1,1',round:'100,0',ko:'11,0'} as const)[event.type]);
      }
    } else this.accumulator=0;
    this.renderer.draw(this.game,this.paused(),this.debug());
    this.raf=requestAnimationFrame(t=>this.loop(t));
  }
  toggleControls():void {this.showControls.update(v=>!v);}
  togglePause():void {
    if(this.screen()!=='battle') return;
    this.paused.update(value=>!value);this.release();
    if(!this.paused()) this.arena?.nativeElement.focus();
  }
  returnToMenu():void {this.stopLoop();this.release();this.game=undefined;this.screen.set('menu');this.paused.set(false);}
  returnToSelection():void {this.stopLoop();this.release();this.game=undefined;this.chooseMode(this.mode());}
  toggleSound():void {
    this.muted.update(v=>!v);this.assets.muted=this.muted();
    if(this.data&&!this.muted()) void this.assets.unlock(this.data).catch(()=>undefined);
    try {localStorage.setItem('dbz-web-muted',String(this.muted()));} catch { /* Optional preference. */ }
  }
  fullscreen():void {const element=document.querySelector('.game-shell');if(document.fullscreenElement) void document.exitFullscreen();else void element?.requestFullscreen().catch(()=>this.notice.set('Tela cheia indisponível.'));}
  keyLabel(code:string):string {return code.replace('Key','').replace('ArrowLeft','←').replace('ArrowRight','→').replace('ArrowUp','↑').replace('ArrowDown','↓').replace('ShiftRight','Shift dir.').replace('ShiftLeft','Shift esq.');}
  binding(side:number,action:keyof Controls):string {return this.keyLabel(Object.entries(this.keys()[side]).find(([,v])=>v===action)?.[0]??'—');}
  private saveKeys():void {try {localStorage.setItem('dbz-web-controls-v1',JSON.stringify(this.keys()));} catch {this.notice.set('Os controles funcionam nesta sessão; o navegador bloqueou a persistência.');}}
  resetKeys():void {this.keys.set(DEFAULT_KEYS.map(k=>({...k})));this.remapping.set(null);this.saveKeys();}
  @HostListener('window:keydown',['$event']) keydown(event:KeyboardEvent):void {
    if(event.ctrlKey||event.metaKey||event.altKey) return;
    const remap=this.remapping();
    if(remap) {
      event.preventDefault();if(event.code==='Escape'){this.remapping.set(null);return;}
      if(!/^(Key[A-Z]|Arrow(Left|Right|Up|Down)|Digit[0-9]|Space|Shift(Left|Right))$/.test(event.code)) return;
      const maps=this.keys().map(k=>({...k}));
      if(maps.some(map=>map[event.code]!==undefined)&&maps[remap.side][event.code]!==remap.action) {this.notice.set('Essa tecla já está em uso. Escolha outra.');return;}
      for(const [key,value] of Object.entries(maps[remap.side])) if(value===remap.action) delete maps[remap.side][key];
      maps[remap.side][event.code]=remap.action;this.keys.set(maps);this.remapping.set(null);this.notice.set('');this.saveKeys();return;
    }
    if(this.screen()==='battle') {
      if(event.code==='Escape') {event.preventDefault();if(!event.repeat) {if(this.game?.phase==='matchOver') this.returnToSelection();else this.togglePause();}return;}
      if(event.code==='Enter'&&this.game?.phase==='matchOver') {event.preventDefault();if(!event.repeat) void this.start();return;}
      if((event.target as HTMLElement)?.tagName==='BUTTON') return;
      for(let side=0;side<2;side++) {const action=this.keys()[side][event.code];if(action){event.preventDefault();this.inputs[side][action]=true;if(!event.repeat)this.pressed[side][action]=true;}}
    } else if(this.screen()==='select') {
      if(event.code==='Escape') {event.preventDefault();this.returnToMenu();return;}
      // Buttons retain their normal keyboard activation/accessibility.
      if((event.target as HTMLElement)?.tagName==='BUTTON') return;
      const p2=['KeyI','KeyJ','KeyK','KeyL','KeyR','KeyT','ShiftRight','KeyF'].includes(event.code),side=p2?1:0;
      if(side===1&&this.mode()==='single') return;
      const deltas:Record<string,number>={ArrowLeft:-1,ArrowRight:1,ArrowUp:-3,ArrowDown:3,KeyJ:-1,KeyL:1,KeyI:-3,KeyK:3};
      if(deltas[event.code]!==undefined) {
        event.preventDefault();const cursors=[...this.cursor()] as [number,number];
        cursors[side]=(cursors[side]+deltas[event.code]+this.data!.catalog.length)%this.data!.catalog.length;
        this.cursor.set(cursors);this.page.set(Math.floor(cursors[side]/12));
      } else if(['KeyA','KeyS','KeyR','KeyT'].includes(event.code)) {event.preventDefault();this.pageBy(['KeyA','KeyR'].includes(event.code)?-1:1);}
      else if(['Enter','KeyZ','KeyF','ShiftRight'].includes(event.code)) {
        event.preventDefault();if(event.repeat) return;
        if(this.selected()[0]&&this.selected()[1]) void this.start();else this.choose(this.data!.catalog[this.cursor()[side]],side);
      }
    }
  }
  @HostListener('window:keyup',['$event']) keyup(event:KeyboardEvent):void {for(let side=0;side<2;side++){const action=this.keys()[side][event.code];if(action)this.inputs[side][action]=false;}}
  @HostListener('window:blur') blur():void {this.release();if(this.screen()==='battle'&&this.game?.phase!=='matchOver') this.paused.set(true);}
  @HostListener('document:visibilitychange') visibility():void {if(document.hidden) this.blur();}
  release():void {this.inputs=[emptyControls(),emptyControls()];this.pressed=[emptyControls(),emptyControls()];}
  private stopLoop():void {cancelAnimationFrame(this.raf);this.raf=0;}
  ngOnDestroy():void {this.destroyed=true;this.stopLoop();this.assets.destroy();}
}
