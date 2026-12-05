"""Execute the actual Lua selection rules through the installed Lua shared library."""
import ctypes as C
import ctypes.util
import json
from pathlib import Path
import subprocess
import unittest
ROOT=Path(__file__).resolve().parents[1]

class ArcadeTests(unittest.TestCase):
    def lua(self, code):
        lib=C.CDLL(ctypes.util.find_library('lua5.3'))
        lib.luaL_newstate.restype=C.c_void_p
        lib.luaL_openlibs.argtypes=[C.c_void_p]
        lib.luaL_loadstring.argtypes=[C.c_void_p,C.c_char_p]
        lib.lua_pcallk.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_longlong,C.c_void_p]
        lib.lua_tolstring.argtypes=[C.c_void_p,C.c_int,C.c_void_p];lib.lua_tolstring.restype=C.c_char_p
        lib.lua_close.argtypes=[C.c_void_p]
        state=lib.luaL_newstate();lib.luaL_openlibs(state)
        script="package.path="+json.dumps(str(ROOT/'engine/?.lua'))+"..';'..package.path; local R=require('data.arcade.rules'); "+code
        try:
            status=lib.luaL_loadstring(state,script.encode()) or lib.lua_pcallk(state,0,0,0,0,None)
            self.assertEqual(status,0,lib.lua_tolstring(state,-1,None))
        finally: lib.lua_close(state)

    def test_single_both_choices(self):
        self.lua("""local count=0;for fighter,i in pairs(R.available) do
        local s=R.new('single');s.cursor[1]=i;assert(R.confirm(s,1));local m=R.match(s);
        assert(m.p1char[1]==fighter and m.p2char[1]==R.opponents[fighter]);count=count+1
        end;assert(count==4)""")

    def test_local_all_pairs_and_reset(self):
        self.lua("""local count=0;for fa,a in pairs(R.available) do for fb,b in pairs(R.available) do
        local s=R.new('local');s.cursor={a,b};assert(R.confirm(s,1));assert(R.match(s)==nil);
        assert(R.confirm(s,2));local m=R.match(s);assert(m.p1char[1]==fa and m.p2char[1]==fb);
        assert(m.p1pal==1 and m.p2pal==1);assert(R.new('local').selected[1]==nil);count=count+1
        end end;assert(count==16)""")

    def test_every_locked_entry_rejects_both_players(self):
        self.lua("""for i,c in ipairs(R.catalog) do if not c.available then
        for side=1,2 do local s=R.new('local');s.cursor[side]=i;
        assert(not R.confirm(s,side));assert(s.message[side]=='EM BREVE');
        assert(not s.selected[side]);assert(not R.match(s));end end end""")

    def test_independent_pages_and_wrap(self):
        self.lua("""local s=R.new('local');
        R.move(s,1,-12);assert(s.cursor[1]==157);R.move(s,1,12);assert(s.cursor[1]==1);
        s.cursor[1]=12;R.move(s,1,-12);assert(s.cursor[1]==161);
        R.move(s,1,12);assert(s.cursor[1]==5);s.cursor[1]=1;
        for p=2,math.ceil(#R.catalog/12) do R.move(s,1,12);assert(R.page(s.cursor[1])==p);assert(s.cursor[2]==2) end
        s.cursor[1]=#R.catalog;R.move(s,1,1);assert(s.cursor[1]==1);
        R.move(s,1,-1);assert(s.cursor[1]==#R.catalog);
        R.move(s,2,12);assert(R.page(s.cursor[2])==2);assert(s.cursor[1]==#R.catalog)""")

    def test_confirmed_cursor_does_not_move(self):
        self.lua("local s=R.new('local');R.confirm(s,1);assert(not R.move(s,1,12));assert(s.cursor[1]==1)")

    def test_interface_handoff_and_result_with_native_api_stubs(self):
        # Execute the complete module, including absent CLI values (zero Lua returns).
        for mode, a, b, winner in [('single',1,2,2),('single',2,1,1),
                                  ('local',1,2,1),('local',2,1,2),
                                  ('local',1,1,0),('local',2,2,1),
                                  ('single',4,99,1),('single',99,4,2),
                                  ('local',4,99,1),('local',99,99,2)]:
            with self.subTest(mode=mode,a=a,b=b,winner=winner):
                self.lua("""
                local noop=function() end
                for _,name in ipairs({'rectSetLocalcoord','rectSetAlpha','textImgSetLocalcoord',
                'animSetLocalcoord','animUpdate','rectSetWindow','rectSetColor','rectDraw',
                'textImgSetFont','textImgSetPos','textImgSetAlign','textImgSetColor',
                'textImgSetScale','textImgDraw','animSetPos','animSetScale','animDraw',
                'clearColor','sndPlay','resetKey','refresh','setGameMode','setHomeTeam',
                'setMotifElements'}) do _G[name]=noop end
                for _,name in ipairs({'sffNew','fontNew','rectNew','textImgNew','animNew'}) do
                    _G[name]=function() return {} end
                end
                local stage='menu';local finished=false;local downs=0;local handed=0;local initialDown=false
                local frames=0
                refresh=function() frames=frames+1;assert(frames<1000,stage..' '..tostring(finished)..' '..downs) end
                local resultText=''
                textImgSetText=function(_,s)
                    if s=='DRAGON BALL Z' then stage='menu'
                    elseif s=='CHOOSE YOUR FIGHTER' then stage='select'
                    elseif s=='OBSIDIAN ARENA' then stage='vs'
                    elseif s=='RESULT' then stage='result' end
                    if s:find(' WINS') or s=='DRAW' then resultText=s end
                end
                shutdown=function() return false end
                esc=function(v) if v~=nil then return end return stage=='result' end
                getInput=function(_,token)
                    if stage=='menu' and not finished and MODE=='local' and token=='D' and not initialDown then
                        initialDown=true;return true
                    end
                    if stage=='menu' and finished and token=='D' and downs<(MODE=='local' and 2 or 3) then
                        downs=downs+1;return true
                    end
                    if type(token)=='table' then return stage=='menu' or stage=='select' end
                    return false
                end
                getCommandLineValue=function(key)
                    if WINNER==0 then return key=='-time' and '42' or '3' end
                end
                getGameStatsJson=function() return '{}' end
                motif={title_info={cursor={done={snd={default={100,1}}},move={snd={100,0}}},cancel={snd={100,2}}}}
                main={f_start=noop,menu={},f_default=function() main.cpuSide={false,true};main.motif={} end,
                    f_saveBaseRemapInput=noop,f_restoreInput=noop,t_orderChars={default={{0,1}}},
                    f_tableCopy=function(t) return t end}
                start={f_selectReset=noop}
                local original=R.new
                R.new=function() local s=original(MODE);s.cursor={A,B};return s end
                launchFight=function(m)
                    handed=handed+1
                    assert(main.cpuSide[1]==false and main.cpuSide[2]==(MODE=='single'))
                    assert(m.p1char[1]==R.catalog[A].fighter and m.p2char[1]==R.catalog[B].fighter)
                    assert(m.stage=='stages/obsidian.def' and m.continue==false)
                    if WINNER==0 then assert(m.time==42 and m.p1rounds==3 and m.p2rounds==3)
                    else assert(m.time==nil and m.p1rounds==nil) end
                    finished=true
                end
                getWinnerTeam=function() return WINNER end
                dofile(MODULE)
                main.f_start();main.menu.loop()
                assert(handed==1)
                assert(resultText==(WINNER==0 and 'DRAW' or R.catalog[WINNER==1 and A or B].name..' WINS'))
                """.replace('MODE',json.dumps(mode)).replace('WINNER',str(winner))
                .replace('MODULE',json.dumps(str(ROOT/'engine/external/mods/-dbz-arcade.lua')))
                .replace('A,B',f'{a},{b}').replace('catalog[A]',f'catalog[{a}]')
                .replace('catalog[B]',f'catalog[{b}]').replace('and A or B',f'and {a} or {b}'))

    def test_catalog_build_reproducible(self):
        files=[ROOT/'engine/data/arcade/arcade.sff',ROOT/'engine/data/arcade/catalog.lua',ROOT/'engine/data/arcade/opponents.lua']
        before=[p.read_bytes() for p in files]
        subprocess.run(['python3','scripts/build_arcade.py'],cwd=ROOT,check=True,stdout=subprocess.DEVNULL)
        self.assertEqual(before,[p.read_bytes() for p in files])

    def test_launcher_arguments(self):
        # Native flags are forwarded verbatim. Mock only exec's engine process.
        script=(ROOT/'scripts/play.sh').read_text()
        script=script.replace('exec ./Ikemen_GO_Linux', "printf '%s\\n'")
        script=script.replace('cd "$(dirname "$0")/../engine"', 'cd '+str(ROOT/'engine'))
        def run(*args):
            return subprocess.check_output(['bash','-c',script,'launcher',*args],text=True).splitlines()
        self.assertIn('data/arcade/system.def',run())
        self.assertNotIn('-p1',run())
        args=run('--quick-match','-config','/tmp/custom controls.ini','-p2.ai','8')
        self.assertEqual(args[-4:],['-config','/tmp/custom controls.ini','-p2.ai','8'])
        self.assertIn('goku',args);self.assertIn('vegeta',args)
        self.assertNotIn('--quick-match',args)

if __name__=='__main__': unittest.main()
