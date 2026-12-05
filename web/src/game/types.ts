export type FighterId = 'goku' | 'vegeta' | 'piccolo' | 'frieza';
export type Box = [number, number, number, number];
export interface Frame { sprite: string; offset: [number, number]; ticks: number; flipX: boolean; flipY: boolean; hit: Box[]; hurt: Box[]; }
export interface Action { loop: number; frames: Frame[]; }
export interface Sprite { rect: [number, number, number, number, number]; origin: [number, number]; }
export interface Move { damage: number; stun: number; push: number; pause: number; guard: string; }
export interface FighterData { pages: string[]; sprites: Record<string, Sprite>; actions: Record<string, Action>; moves: Record<string, Move>; }
export interface BeamConfig { damage: number; speed: number; startup: number; recovery: number; }
export interface CatalogEntry { id: string; name: string; character: string; available: boolean; fighter: FighterId | ''; order: number; form: string; }
export interface Manifest { version: number; fighters: Record<FighterId, FighterData>; combat: {initial_ki: number; charge_per_tick: number} & Record<FighterId, BeamConfig>; catalog: CatalogEntry[]; opponents: Record<FighterId, FighterId>; sounds: Record<string, string>; }
export interface Controls { left: boolean; right: boolean; up: boolean; down: boolean; lightPunch: boolean; heavyPunch: boolean; lightKick: boolean; heavyKick: boolean; special: boolean; }
export const emptyControls = (): Controls => ({left:false,right:false,up:false,down:false,lightPunch:false,heavyPunch:false,lightKick:false,heavyKick:false,special:false});
export const NAMES: Record<FighterId,string> = {goku:'Goku',vegeta:'Vegeta',piccolo:'Piccolo',frieza:'Freeza'};
export const COLORS: Record<FighterId,string> = {goku:'#ffae51',vegeta:'#a1b6ff',piccolo:'#80d98c',frieza:'#dc9cff'};
export const SPECIALS: Record<FighterId,string> = {goku:'Kamehameha',vegeta:'Galick Gun',piccolo:'Makankosappo',frieza:'Death Beam'};
