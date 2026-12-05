-- Pure selection state: no engine dependency; tested with Lua 5.1-compatible syntax.
local R = {pageSize = 12, columns = 3}
R.catalog = require('data.arcade.catalog')
R.opponents = require('data.arcade.opponents')
R.available = {}
for i,c in ipairs(R.catalog) do
    if c.available then R.available[c.fighter] = i end
end
function R.new(mode)
    assert(mode == 'single' or mode == 'local', 'Invalid mode')
    return {mode = mode, cursor = {R.available.goku, R.available.vegeta}, selected = {}, message = {'', ''}}
end
function R.page(index) return math.floor((index - 1) / R.pageSize) + 1 end
function R.move(s, side, delta)
    if s.selected[side] then return false end
    if math.abs(delta) == R.pageSize then
        local pages = math.ceil(#R.catalog / R.pageSize)
        local page = (R.page(s.cursor[side]) - 1 + delta / R.pageSize) % pages
        local offset = (s.cursor[side] - 1) % R.pageSize
        s.cursor[side] = math.min(page * R.pageSize + offset + 1, #R.catalog)
    else
        s.cursor[side] = (s.cursor[side] - 1 + delta) % #R.catalog + 1
    end
    s.message[side] = ''
    return true
end
function R.confirm(s, side)
    if side == 2 and s.mode == 'single' then return false end
    if s.selected[side] then return false end
    local c = R.catalog[s.cursor[side]]
    if not c.available then s.message[side] = 'EM BREVE'; return false end
    s.selected[side] = c
    if s.mode == 'single' then
        s.selected[2] = R.catalog[R.available[R.opponents[c.fighter]]]
    end
    return true
end
function R.match(s)
    if not s.selected[1] or not s.selected[2] then return nil end
    assert(s.selected[1].available and s.selected[2].available)
    return {p1char = {s.selected[1].fighter}, p2char = {s.selected[2].fighter},
        p1pal = 1, p2pal = 1,
        stage = 'stages/obsidian.def', vsscreen = false, victoryscreen = false,
        winscreen = false, continue = false, quickcontinue = false,
        p1teammode = 'single', p2teammode = 'single', p1numchars = 1, p2numchars = 1}
end
return R
