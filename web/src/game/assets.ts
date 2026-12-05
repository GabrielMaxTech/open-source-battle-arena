import { Manifest } from './types';
export class Assets {
  images=new Map<string,HTMLImageElement>(); sounds=new Map<string,AudioBuffer>();
  audio:AudioContext|null=null; muted=false;
  async load():Promise<Manifest> {
    const response=await fetch('game/manifest.json');
    if(!response.ok) throw new Error('Não foi possível carregar os dados do jogo.');
    const data:Manifest=await response.json();
    const names=['arena-0.png','arena-1.png',...Object.values(data.fighters).flatMap(f=>f.pages)];
    await Promise.all(names.map(name=>new Promise<void>((resolve,reject)=>{
      const image=new Image();image.onload=()=>{this.images.set(name,image);resolve();};
      image.onerror=()=>reject(new Error(`Falha ao carregar ${name}`));image.src=`game/${name}`;
    })));
    return data;
  }
  async unlock(data:Manifest):Promise<void> {
    if(!this.audio) this.audio=new AudioContext();
    await this.audio.resume();
    if(this.sounds.size) return;
    await Promise.all(Object.entries(data.sounds).map(async([key,name])=>{
      try {const response=await fetch(`game/${name}`);if(!response.ok) return;
        this.sounds.set(key,await this.audio!.decodeAudioData(await response.arrayBuffer()));
      } catch { /* A missing optional cue must not prevent playing. */ }
    }));
  }
  play(key:string):void {
    if(this.muted||!this.audio||this.audio.state!=='running') return;
    const buffer=this.sounds.get(key);if(!buffer) return;
    const source=this.audio.createBufferSource(),gain=this.audio.createGain();
    source.buffer=buffer;gain.gain.value=.32;source.connect(gain);gain.connect(this.audio.destination);source.start();
  }
  destroy():void {void this.audio?.close();}
}
