import { test, expect } from '@playwright/test';

test('menu, catalog, local keyboard combat, sound, pause and no runtime requests',async({page})=>{
  const errors:string[]=[],external:string[]=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('request',r=>{if(!r.url().startsWith('http://127.0.0.1:4281')&&!r.url().startsWith('data:'))external.push(r.url());});
  await page.addInitScript(()=>{
    const ctx=AudioContext.prototype,decode=ctx.decodeAudioData;
    (window as any).__decoded=0;
    ctx.decodeAudioData=function(...args:Parameters<typeof decode>) {const result=decode.apply(this,args);result.then(()=>{(window as any).__decoded++;});return result;};
  });
  await page.goto('/');await expect(page.getByRole('button',{name:/Single Player/})).toBeVisible();
  await page.screenshot({path:'test-results/menu.png',fullPage:true});
  await page.getByRole('button',{name:/Multiplayer Local/}).click();
  await expect(page.locator('.fighter-card')).toHaveCount(12);
  await page.getByRole('button',{name:'Gohan (Adult), em breve',exact:true}).click();
  await expect(page.getByRole('status')).toContainText('em breve');
  await page.getByRole('button',{name:'Próxima página'}).click({clickCount:13});
  await expect(page.locator('.catalog-toolbar')).toContainText('14 / 14');
  await expect(page.locator('.fighter-card')).toHaveCount(5);
  await page.getByRole('button',{name:'Próxima página'}).click();
  await page.getByRole('button',{name:'Goku (End), disponível',exact:true}).click();
  await page.getByRole('button',{name:'Vegeta (End), disponível',exact:true}).click();
  await page.screenshot({path:'test-results/selection.png',fullPage:true});
  await page.getByRole('button',{name:/Entrar na arena/}).click();
  const canvas=page.locator('canvas');await expect(canvas).toBeVisible();
  await expect.poll(()=>page.evaluate(()=>(window as any).__decoded)).toBeGreaterThan(0);
  await page.waitForTimeout(2300);
  const requests:string[]=[];page.on('request',r=>requests.push(r.url()));
  await page.route('**/*',r=>r.abort()); // Combat must keep running without the file server.
  await canvas.focus();
  const before=await canvas.screenshot();
  await page.keyboard.down('ArrowRight');await page.keyboard.down('j');await page.waitForTimeout(330);
  await page.keyboard.up('ArrowRight');await page.keyboard.up('j');
  const moved=await canvas.screenshot();expect(moved.equals(before)).toBe(false);
  await page.keyboard.down('z');await page.keyboard.down('x');await page.waitForTimeout(2200);
  await page.keyboard.up('z');await page.keyboard.up('x');
  const ki=await canvas.evaluate(c=>Array.from((c as HTMLCanvasElement).getContext('2d')!.getImageData(100,84,1,1).data));
  expect(ki[0]).toBeGreaterThan(150); // Filled P1 Ki bar uses Goku's bright orange.
  await page.keyboard.press('d');await page.waitForTimeout(1300);
  const life=await canvas.evaluate(c=>Array.from((c as HTMLCanvasElement).getContext('2d')!.getImageData(570,55,1,1).data));
  expect(life.slice(0,3)).toEqual([83,52,54]); // P2 life lost: dark portion of health bar.
  await page.screenshot({path:'test-results/battle.png',fullPage:true});
  await page.keyboard.press('Escape');await expect(page.getByRole('button',{name:'Continuar',exact:true})).toBeVisible();
  await page.getByRole('button',{name:'Continuar',exact:true}).click();
  await page.evaluate(()=>window.dispatchEvent(new Event('blur')));
  await expect(page.getByRole('button',{name:'Continuar',exact:true})).toBeVisible();
  expect(requests).toEqual([]);expect(errors).toEqual([]);expect(external).toEqual([]);
});

test('controls persist across reload; native settings are never requested; responsive layout',async({page})=>{
  const requests:string[]=[];page.on('request',r=>requests.push(r.url()));
  await page.goto('/');await page.getByRole('button',{name:'Controles e opções',exact:true}).click();
  await page.locator('.controls-panel').first().getByRole('button',{name:'D',exact:true}).click();
  await page.keyboard.press('c');await expect(page.locator('.controls-panel').first().getByRole('button',{name:'C',exact:true})).toBeVisible();
  await page.reload();await page.getByRole('button',{name:'Controles e opções',exact:true}).click();
  await expect(page.locator('.controls-panel').first().getByRole('button',{name:'C',exact:true})).toBeVisible();
  expect(requests.some(r=>r.includes('config.ini')||r.includes('/engine/'))).toBe(false);
  await page.setViewportSize({width:390,height:844});
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
  await page.screenshot({path:'test-results/mobile-options.png',fullPage:true});
  await page.getByRole('button',{name:'← Menu',exact:true}).click();
  await page.screenshot({path:'test-results/mobile-menu.png',fullPage:true});
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
});

test('single player selects the original opponent and can render each available fighter',async({page})=>{
  const errors:string[]=[];page.on('pageerror',e=>errors.push(e.message));
  for(const [name,opponent] of [['Goku (End)','Vegeta'],['Vegeta (End)','Goku'],['Piccolo (Early)','Freeza'],['Frieza (Z) - Final Form','Piccolo']]) {
    await page.goto('/');await page.getByRole('button',{name:/Single Player/}).click();
    const fighter=page.getByRole('button',{name:`${name}, disponível`,exact:true});
    for(let p=0;p<14 && await fighter.count()===0;p++) await page.getByRole('button',{name:'Próxima página'}).click();
    await page.getByRole('button',{name:`${name}, disponível`,exact:true}).click();
    await expect(page.locator('.player-preview.p2 strong')).toHaveText(opponent);
    await page.getByRole('button',{name:/Entrar na arena/}).click();await expect(page.locator('canvas')).toBeVisible();
    await page.waitForTimeout(500);expect(await page.locator('canvas').evaluate(c=>c.width)).toBe(960);
  }
  expect(errors).toEqual([]);
});
