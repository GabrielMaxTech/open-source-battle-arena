import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { Battle } from '../../web/src/game/simulation.ts';
import { emptyControls, type Controls, type FighterId, type Manifest } from '../../web/src/game/types.ts';
const data=JSON.parse(readFileSync(new URL('../../web/public/game/manifest.json',import.meta.url),'utf8')) as Manifest;
const ids=Object.keys(data.fighters) as FighterId[];
const input=(patch:Partial<Controls>={}):Controls=>({...emptyControls(),...patch});
function ready(a:FighterId='goku',b:FighterId='vegeta') {const game=new Battle(data,a,b);game.phase='fight';return game;}
function ticks(game:Battle,count:number,a:Partial<Controls>={},b:Partial<Controls>={}) {for(let i=0;i<count;i++)game.step([input(a),input(b)]);}
function close(game:Battle) {game.fighters[0].x=210;game.fighters[1].x=247;}
test('export contains four fighters, 161 slots and all referenced sprites',()=>{
 assert.equal(ids.length,4);assert.equal(data.catalog.length,161);assert.equal(data.catalog.filter(c=>c.available).length,4);
 for(const id of ids) for(const a of Object.values(data.fighters[id].actions)) for(const f of a.frames) {
  if(!f.sprite.startsWith('-')) assert.ok(data.fighters[id].sprites[f.sprite]);
  for(const b of [...f.hit,...f.hurt]) {assert.ok(b[0]<=b[2]);assert.ok(b[1]<=b[3]);}
 }
});
test('all 16 pairs run, including mirrors, and push boxes prevent overlap',()=>{
 for(const a of ids) for(const b of ids) {const g=ready(a,b);ticks(g,240,{right:true},{left:true});assert.equal(g.fighters[0].life,1000);assert.ok(g.fighters[0].x<g.fighters[1].x);}
});
test('movement, crouching, jump and landing',()=>{
 const g=ready(),f=g.fighters[0];ticks(g,10,{right:true});assert.ok(Math.abs(f.x-198)<1e-8);ticks(g,1,{down:true});assert.equal(f.action,11);
 ticks(g,1,{up:true});assert.ok(f.y<0);ticks(g,65);assert.equal(f.y,0);assert.equal(f.action,0);
});
test('normal deals source damage once per press, and recovers for next attack',()=>{
 const g=ready();close(g);ticks(g,35,{lightPunch:true});assert.equal(g.fighters[1].life,977);
 g.fighters[1].x=g.fighters[0].x+37;ticks(g,1);ticks(g,35,{lightPunch:true});assert.equal(g.fighters[1].life,954);
});
test('normals miss outside AIR collision reach',()=>{const g=ready();ticks(g,40,{heavyKick:true});assert.equal(g.fighters[1].life,1000);});
test('standing guard blocks mids, while lows require crouching',()=>{
 const g=ready();close(g);ticks(g,30,{lightPunch:true},{right:true});assert.equal(g.fighters[1].life,1000);
 const low=ready();close(low);ticks(low,30,{down:true,lightPunch:true},{right:true});assert.equal(low.fighters[1].life,977);
 const crouch=ready();close(crouch);ticks(crouch,30,{down:true,lightPunch:true},{right:true,down:true});assert.equal(crouch.fighters[1].life,1000);
});
test('Ki starts at zero, caps at 3000, charge does not attack',()=>{
 const g=ready();assert.equal(g.fighters[0].ki,0);ticks(g,200,{lightKick:true,heavyKick:true});
 assert.equal(g.fighters[0].ki,3000);assert.equal(g.fighters[0].action,7000);assert.equal(g.fighters[1].life,1000);
});
test('all specials pay once, respect startup and inflict configured damage',()=>{
 for(const id of ids) {const g=ready(id);g.fighters[0].ki=1000;ticks(g,1,{special:true});assert.equal(g.fighters[0].ki,0);assert.equal(g.projectiles.length,0);
 ticks(g,data.combat[id].startup-1,{special:true});assert.equal(g.projectiles.length,0);ticks(g,70,{special:true});assert.equal(g.fighters[1].life,1000-data.combat[id].damage,id);assert.equal(g.fighters[0].ki,0);}
});
test('insufficient Ki prevents a special; interruption does not refund cost',()=>{
 const g=ready();ticks(g,1,{special:true});assert.notEqual(g.fighters[0].action,7100);
 const interrupted=ready();close(interrupted);interrupted.fighters[0].ki=1000;
 ticks(interrupted,1,{special:true},{lightPunch:true});ticks(interrupted,25);assert.equal(interrupted.fighters[0].ki,0);assert.equal(interrupted.projectiles.length,0);assert.ok(interrupted.fighters[0].life<1000);
});
test('quarter-circle works in both directions',()=>{
 for(const side of [0,1]) {const g=ready();g.fighters[side].ki=1000;
 const step=(a:Partial<Controls>)=>g.step(side===0?[input(a),input()]:[input(),input(a)]);
 step({down:true});step({down:true,...(side===0?{right:true}:{left:true})});step({heavyPunch:true,...(side===0?{right:true}:{left:true})});
 assert.equal(g.fighters[side].action,7100);assert.equal(g.fighters[side].ki,0);}
});
test('KO advances rounds, resets life/Ki, two wins end a match',()=>{
 const g=ready();close(g);g.fighters[1].life=1;g.fighters[0].ki=2200;ticks(g,25,{lightPunch:true});assert.equal(g.phase,'roundOver');assert.equal(g.fighters[0].wins,1);
 ticks(g,300);assert.equal(g.fighters[0].ki,0);assert.equal(g.fighters[1].life,1000);assert.equal(g.round,2);
 close(g);g.fighters[1].life=1;ticks(g,30,{lightPunch:true});ticks(g,200);assert.equal(g.phase,'matchOver');assert.equal(g.winner,0);
});
test('timeout chooses highest life, ties award no wins',()=>{
 const g=ready();g.remaining=1;g.fighters[0].life=800;ticks(g,1);assert.equal(g.roundWinner,1);
 const tie=ready();tie.remaining=1;ticks(tie,1);assert.equal(tie.roundWinner,null);assert.equal(tie.fighters[0].wins,0);
});
test('identical input streams reproduce the same simulation state',()=>{
 const a=ready(),b=ready();for(let i=0;i<1800;i++) {const controls:[Controls,Controls]=[input({right:i%120<40,lightPunch:i%31===0,lightKick:i%100>60,heavyKick:i%100>60,special:i%190===0}),input({left:i%130<40,heavyPunch:i%33===0,up:i%200===0})];a.step(controls);b.step(controls);}assert.deepEqual(a.fighters,b.fighters);assert.deepEqual(a.projectiles,b.projectiles);
});
test('local CPU can complete a match against an idle player',()=>{const g=new Battle(data,'goku','vegeta',true);ticks(g,30000);assert.equal(g.phase,'matchOver');assert.equal(g.winner,1);});
