-- Local motif extension; no modifications to upstream Lua or combat data.
local R = require('data.arcade.rules')
local sff = sffNew('data/arcade/arcade.sff')
local font = fontNew('font/f-6x9.def')
local smallFont = fontNew('font/default-3x5.def')
local gold, white, red, blue = {211,173,92}, {221,215,194}, {234,91,73}, {96,166,237}
local rectangle = rectNew()
rectSetLocalcoord(rectangle, 320, 240)
rectSetAlpha(rectangle, 255, 0)
local txt = textImgNew()
textImgSetLocalcoord(txt, 320, 240)
local portraits = {}
for i = 0, #R.catalog do
    portraits[i] = animNew(sff, '0,' .. i .. ',0,0,-1')
    animSetLocalcoord(portraits[i], 320, 240)
    animUpdate(portraits[i])
end
for _, c in ipairs(R.catalog) do
    if c.portrait_large then
        local a = animNew(sff, '0,' .. c.portrait_large .. ',0,0,-1')
        animSetLocalcoord(a,320,240); animUpdate(a)
        portraits[c.portrait_large] = a
    end
end
local function box(x,y,w,h,c)
    rectSetWindow(rectangle,x,y,x+w,y+h)
    rectSetColor(rectangle,c[1],c[2],c[3])
    rectDraw(rectangle)
end
local function text(value,x,y,c,scale,small)
    textImgSetFont(txt,small and smallFont or font)
    textImgSetText(txt,value)
    textImgSetPos(txt,x,y)
    textImgSetAlign(txt,0)
    textImgSetColor(txt,c[1],c[2],c[3])
    textImgSetScale(txt,scale or 1,scale or 1)
    textImgDraw(txt)
end
local function portrait(c,x,y,scale)
    local a=portraits[c.portrait]
    if c.portrait_large and scale >= 1 then
        a=portraits[c.portrait_large]; scale=scale/2
    end
    animSetPos(a,x,y); animSetScale(a,scale,scale); animDraw(a)
end
local function base(title)
    if shutdown() then os.exit() end
    clearColor(12,12,18)
    animDraw(portraits[0])
    box(12,7,296,27,{12,13,18}); box(12,35,296,1,gold)
    text(title,160,25,gold,1.3)
    box(12,218,296,1,gold)
end
local function sound(kind)
    local a=kind=='done' and motif.title_info.cursor.done.snd.default or
        kind=='cancel' and motif.title_info.cancel.snd or motif.title_info.cursor.move.snd
    sndPlay(motif.Snd,a[1],a[2])
end
local function canceled() return esc() or getInput(-1,'m') end
local function done(side) return getInput(side,{'a','b','c','z','s'}) end
local function trace(event,detail)
    local path=os.getenv('DBZ_ARCADE_TRACE')
    if not path then return end
    local f=assert(io.open(path,'a'));f:write(event .. (detail and ' ' .. detail or '') .. '\n');f:close()
end
local function waitRelease()
    -- Prevent the previous screen's confirmation from carrying into this one.
    for i=1,12 do refresh() end
    esc(false);resetKey()
end
local function grid(s,side,x)
    local current=s.cursor[side]
    local page=R.page(current)
    local color=side==1 and red or blue
    text('P'..side..'  '..page..'/'..math.ceil(#R.catalog/R.pageSize),x+72,47,color,1,true)
    local first=(page-1)*R.pageSize+1
    for n=0,R.pageSize-1 do
        local i=first+n;local c=R.catalog[i]
        if c then
            local cx=x+(n%3)*48;local cy=55+math.floor(n/3)*37
            box(cx,cy,44,35,i==current and color or {77,67,50})
            box(cx+1,cy+1,42,33,{12,14,19})
            portrait(c,cx+10,cy+2,.5)
            text(tostring(c.order),cx+37,cy+9,gold,1,true)
            text(c.character:sub(1,10),cx+22,cy+32,c.available and white or {106,108,116},1,true)
            if i==current then
                text(s.selected[side] and 'OK' or 'P'..side,cx+6,cy+9,color,1,true)
            end
        end
    end
    local c=R.catalog[current]
    text(c.name,x+72,208,color,math.min(1,140 / (#c.name*6)))
    text(s.message[side]~='' and s.message[side] or s.selected[side] and 'CONFIRMADO' or
        c.available and 'PRONTO' or 'EM BREVE',x+72,216,c.available and gold or white,1,true)
end
local function select(mode)
    local s=R.new(mode);waitRelease();trace('select',mode)
    while true do
        base('CHOOSE YOUR FIGHTER')
        grid(s,1,16)
        if mode=='local' then grid(s,2,164)
        else
            local c=R.catalog[s.cursor[1]]
            portrait(c,183,63,2)
            text('SLOT '..c.order,231,57,gold,1,true)
            text(c.available and 'AVAILABLE' or 'EM BREVE',231,174,gold,1)
            text('SINGLE PLAYER',231,194,red,1,true)
            text('OPPONENT: CPU',231,207,white,1,true)
        end
        text('DIRECOES: MOVER  /  X,Y: PAGINA  /  A: OK  /  ESC: VOLTAR',160,231,white,1,true)
        if canceled() then esc(false);sound('cancel');return end
        for side=1,mode=='local' and 2 or 1 do
            local delta=0
            if getInput(side,'U') then delta=-3 elseif getInput(side,'D') then delta=3
            elseif getInput(side,'L') then delta=-1 elseif getInput(side,'R') then delta=1
            elseif getInput(side,'x') then delta=-12 elseif getInput(side,'y') then delta=12 end
            if delta~=0 and R.move(s,side,delta) then
                sound('move');trace('cursor',side..' '..s.cursor[side])
            elseif done(side) then
                local ok=R.confirm(s,side);sound(ok and 'done' or 'cancel')
                trace(ok and 'confirm' or 'locked',side..' '..s.cursor[side])
            end
        end
        refresh()
        if R.match(s) then return s end
    end
end
local function versus(s)
    trace('vs',s.selected[1].fighter..' '..s.selected[2].fighter)
    for frame=1,100 do
        base('OBSIDIAN ARENA')
        portrait(s.selected[1],27,57,2)
        portrait(s.selected[2],197,57,2)
        text('VS',160,116,gold,2)
        text(s.selected[1].name,75,177,red,math.min(1.4,140 / (#s.selected[1].name*6)))
        text(s.selected[2].name,245,177,blue,math.min(1.4,140 / (#s.selected[2].name*6)))
        text(s.mode=='single' and 'PLAYER 1    /    CPU' or 'PLAYER 1    /    PLAYER 2',160,201,white,1,true)
        if canceled() then esc(false);return false end
        refresh()
    end
    return true
end
local function fight(s)
    main.f_default()
    main.cpuSide={false,s.mode=='single'}
    main.selectMenu={false,false}
    main.f_saveBaseRemapInput()
    main.pauseMenu=true
    setGameMode(s.mode=='single' and 'freebattle' or 'versus')
    setHomeTeam(1)
    setMotifElements(main.motif)
    start.f_selectReset(true)
    main.t_availableChars=main.f_tableCopy(main.t_orderChars.default)
    start.exit=false
    start.characterchange=false
    local match=R.match(s)
    match.time=tonumber(getCommandLineValue('-time') or '')
    match.p1rounds=tonumber(getCommandLineValue('-rounds') or '')
    match.p2rounds=match.p1rounds
    launchFight(match)
    local winner=getWinnerTeam()
    trace('stats',getGameStatsJson())
    main.f_restoreInput()
    esc(false)
    if winner<0 then trace('aborted');return end
    waitRelease()
    trace('result',tostring(winner))
    while true do
        base('RESULT')
        if winner==1 or winner==2 then
            portrait(s.selected[winner],112,47,2)
            text(s.selected[winner].name..' WINS',160,164,gold,1.5)
            text(winner==2 and s.mode=='single' and 'CPU VENCEU' or 'PLAYER '..winner..' VENCEU',160,186,white,1)
        else text('DRAW',160,130,gold,2) end
        text('A / START: NOVA SELECAO     ESC: MENU',160,231,white,1,true)
        if canceled() then esc(false);return end
        if done(1) or done(2) then sound('done');return true end
        refresh()
    end
end
local function arcadeLoop()
    local item=1
    local items={'Single Player','Multiplayer Local','Options','Exit'}
    trace('menu')
    while true do
        base('DRAGON BALL Z')
        text('OBSIDIAN  /  ARCADE',160,60,gold,1.3)
        text('MKII INSPIRED  -  ORIGINAL INTERFACE ART',160,75,white,1,true)
        for i,label in ipairs(items) do
            local y=94+(i-1)*27
            box(54,y,212,23,i==item and {88,35,30} or {16,17,22})
            box(54,y,2,23,i==item and gold or {70,62,49})
            text(label,160,y+16,i==item and gold or white,1.3)
        end
        text('DIRECOES: NAVEGAR   A / START: CONFIRMAR',160,231,white,1,true)
        if getInput(-1,'U') then item=(item-2)%4+1;sound('move')
        elseif getInput(-1,'D') then item=item%4+1;sound('move')
        elseif done(-1) then
            sound('done')
            if item==4 then return
            elseif item==3 then options.menu.loop();waitRelease();trace('menu')
            else
                local mode=item==1 and 'single' or 'local'
                while true do
                    local s=select(mode)
                    if not s or not versus(s) or not fight(s) then break end
                end
                main.f_default();waitRelease();trace('menu')
            end
        end
        refresh()
    end
end
local nativeStart=main.f_start
main.f_start=function(...)
    nativeStart(...)
    main.menu.loop=arcadeLoop
end
return R
