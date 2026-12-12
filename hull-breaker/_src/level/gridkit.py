"""A small level kit for the early (playtest) builds of Decks 05 to 12.

Decks 01 to 04 were drawn cell by cell (level/deck0N/build_level.py). The later decks start rougher: rooms sit on a
coarse grid and are joined by short corridors, and objects are dropped on free floor by a seeded shuffle, so a deck's
layout is a page of data and can be redrawn by hand once its design settles. The output is the same level.json (format 1).

    lv = Level(96, 80)
    lv.room('platform', 'TRAM PLATFORM E', gx=2, gy=0, w=22, h=6, wall='h', floor=2, light=COOL)
    lv.link('platform', 'control', door='D')          # corridor, door at the far end ('b'); at='a' puts it at the near end
    lv.use('control', 'F', side='n')                   # a usable wall on a room's north wall
    lv.fill('control', '@ h C 6 + e l:log_id $:Asset name K')

Geometry characters and object characters are separate layers (level.json `geo` and `obj`), so they never clash.
Every placement is checked: objects only on free floor, walls only on walls, and every room reachable when locked
doors are treated as open (`check`).
"""
import json, random

FLOORS = ['deckplate', 'tile', 'grating', 'clinic', 'carpet', 'soil']
DOORS = set('DX123456789')
SOLID_DECOR = set('KtbgAMO')          # object characters that are solid decor (and barrels): only placed against a wall
SPECIAL = set('FQLOIKUVYZJNRSGECPAB')  # usable / special wall characters (kept clear of vents and paint)


class Level:
    def __init__(self, w, h, cw=18, ch=14, ox=2, oy=2, seed=5):
        self.W, self.H, self.cw, self.ch, self.ox, self.oy = w, h, cw, ch, ox, oy
        self.G = [['#'] * w for _ in range(h)]
        self.O = [[' '] * w for _ in range(h)]
        self.zones, self.rect, self.secret, self.rooms = [], {}, set(), []
        self.logs, self.assets, self.openings = {}, {}, set()
        self.rng = random.Random(seed)

    # ---------------- rooms and corridors ----------------
    def room(self, zid, name, gx, gy, w, h, wall='#', floor=0, light=None, power=False, secret=False, dark=False, dx=0, dy=0):
        cx = self.ox + gx * self.cw + self.cw // 2 + dx
        cy = self.oy + gy * self.ch + self.ch // 2 + dy
        x1, y1 = cx - w // 2, cy - h // 2
        x2, y2 = x1 + w - 1, y1 + h - 1
        assert 1 <= x1 and x2 <= self.W - 2 and 1 <= y1 and y2 <= self.H - 2, ('room off the map', zid, x1, y1, x2, y2)
        for y in range(y1 - 1, y2 + 2):
            for x in range(x1 - 1, x2 + 2):
                if x1 <= x <= x2 and y1 <= y <= y2:
                    assert self.G[y][x] == '#', ('rooms overlap', zid, x, y)
                    self.G[y][x] = '.'
                elif self.G[y][x] == '#': self.G[y][x] = wall
        z = dict(id=zid, name=name, x1=x1, y1=y1, x2=x2, y2=y2, floor=FLOORS[floor], power=power, secret=secret, dark=dark)
        if light: z['light'] = light
        self.zones.append(z); self.rect[zid] = (x1, y1, x2, y2); self.rooms.append(zid)
        if secret: self.secret.add(zid)
        return z

    def link(self, a, b, door='D', at='b', off=0, name=None, floor=2, light=None, far=None):
        """A straight corridor from room a to room b (side by side or one above the other), with `door` in the wall of
        `at` (a or b) and an open doorway (or `far`, a second door) at the other end. `off` shifts it along the shared span."""
        ax1, ay1, ax2, ay2 = self.rect[a]; bx1, by1, bx2, by2 = self.rect[b]
        if ax2 < bx1 or bx2 < ax1:   # side by side
            lo, hi = max(ay1, by1), min(ay2, by2)
            assert lo <= hi, ('no shared span', a, b)
            y = (lo + hi) // 2 + off; assert lo <= y <= hi, ('offset out of span', a, b)
            (wx, ex) = (ax2 + 1, bx1 - 1) if ax2 < bx1 else (bx2 + 1, ax1 - 1)
            cells = [(x, y) for x in range(wx, ex + 1)]
            ends = {a: (wx, y) if ax2 < bx1 else (ex, y), b: (ex, y) if ax2 < bx1 else (wx, y)}
        else:                        # one above the other
            lo, hi = max(ax1, bx1), min(ax2, bx2)
            assert lo <= hi and (ay2 < by1 or by2 < ay1), ('no shared span', a, b)
            x = (lo + hi) // 2 + off; assert lo <= x <= hi, ('offset out of span', a, b)
            (ny, sy) = (ay2 + 1, by1 - 1) if ay2 < by1 else (by2 + 1, ay1 - 1)
            cells = [(x, y) for y in range(ny, sy + 1)]
            ends = {a: (x, ny) if ay2 < by1 else (x, sy), b: (x, sy) if ay2 < by1 else (x, ny)}
        for (x, y) in cells: self.G[y][x] = '.'
        dx, dy = ends[b if at == 'b' else a]
        self.G[dy][dx] = door
        ox_, oy_ = ends[a if at == 'b' else b]
        if far: self.G[oy_][ox_] = far
        self.openings.update(cells)
        inner = [c for c in cells if c not in ends.values()]
        if inner:
            xs, ys = [c[0] for c in inner], [c[1] for c in inner]
            sec = a in self.secret or b in self.secret
            z = dict(id=f'{a}_{b}', name=name or 'SERVICE PASSAGE', x1=min(xs), y1=min(ys), x2=max(xs), y2=max(ys),
                     floor=FLOORS[floor], power=False, secret=sec, dark=False)
            if light: z['light'] = light
            self.zones.append(z); self.rect[z['id']] = (z['x1'], z['y1'], z['x2'], z['y2'])
            if sec: self.secret.add(z['id'])
        return ends

    def block(self, x1, y1, x2, y2, ch='='):
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1): self.G[y][x] = ch

    def rel(self, zid, fx, fy):
        x1, y1, x2, y2 = self.rect[zid]
        return x1 + round(fx * (x2 - x1)), y1 + round(fy * (y2 - y1))

    def pillars(self, zid, ch='=', step=4, inset=2):
        """Square pillars on a lattice inside a room (never next to a doorway, never closing a path)."""
        x1, y1, x2, y2 = self.rect[zid]
        for y in range(y1 + inset, y2 - inset + 1, step):
            for x in range(x1 + inset, x2 - inset + 1, step):
                if not self._near_opening(x, y, 2): self.G[y][x] = ch

    # ---------------- walls ----------------
    def _ring(self, zid, side):
        x1, y1, x2, y2 = self.rect[zid]
        if side == 'n': return [(x, y1 - 1) for x in range(x1 + 1, x2)]
        if side == 's': return [(x, y2 + 1) for x in range(x1 + 1, x2)]
        if side == 'w': return [(x1 - 1, y) for y in range(y1 + 1, y2)]
        return [(x2 + 1, y) for y in range(y1 + 1, y2)]

    def _near_opening(self, x, y, d=1):
        return any((x + i, y + j) in self.openings or self.G[y + j][x + i] in DOORS
                   for i in range(-d, d + 1) for j in range(-d, d + 1) if 0 <= y + j < self.H and 0 <= x + i < self.W)

    def spot(self, zid, side='n', t=.5):
        cands = [(x, y) for (x, y) in self._ring(zid, side) if self.G[y][x] not in DOORS | SPECIAL | {'.'} and not self._near_opening(x, y)]
        assert cands, ('no free wall', zid, side)
        return cands[min(len(cands) - 1, int(t * len(cands)))]

    def use(self, zid, ch, side='n', t=.5):
        x, y = self.spot(zid, side, t); self.G[y][x] = ch; return (x, y)

    def paint(self, zid, ch, side, ts=(.2, .8)):
        for t in ts:
            try: x, y = self.spot(zid, side, t)
            except AssertionError: continue
            self.G[y][x] = ch

    def windows(self, zid, side='n', ch='w', moon=None):
        for (x, y) in self._ring(zid, side):
            if self.G[y][x] not in DOORS | SPECIAL | {'.'} and not self._near_opening(x, y): self.G[y][x] = ch
        if moon:
            x, y = self.spot(zid, side, .5); self.G[y][x] = moon

    def vents(self, ch='v'):
        """One or two vents per open room on a plain wall (crawlers and ambushes come out of them)."""
        for zid in self.rooms:
            if zid in self.secret: continue
            z = {'id': zid}
            x1, y1, x2, y2 = self.rect[z['id']]
            picks = [.3, .75] if x2 - x1 > 12 else [.5]
            for t, side in zip(picks, ['n', 's']):
                try: x, y = self.spot(z['id'], side, t)
                except AssertionError: continue
                if self.G[y][x] in '#=': self.G[y][x] = ch

    # ---------------- objects ----------------
    def free(self, zid, wallside=False):
        x1, y1, x2, y2 = self.rect[zid]
        out = []
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                if self.G[y][x] != '.' or self.O[y][x] != ' ' or self._near_opening(x, y): continue
                touching = x in (x1, x2) or y in (y1, y2)
                if wallside and not touching: continue
                if wallside and (x in (x1, x2) and y in (y1, y2)): continue   # keep corners free
                out.append((x, y))
        return out

    def put(self, x, y, ch):
        assert self.G[y][x] == '.', ('object off floor', ch, x, y, self.G[y][x])
        assert self.O[y][x] == ' ', ('two objects on one cell', ch, x, y, self.O[y][x])
        self.O[y][x] = ch

    def fill(self, zid, spec):
        """Tokens: one object character each; `l:log_id` (an audio log), `$:Asset name` (asset tags may have spaces, so
        use `$:Name_with_underscores`), `ch@fx,fy` (at a fraction of the room)."""
        for tok in spec.split():
            at = None
            if '@' in tok[1:] and tok[0] not in 'l$':
                i = tok.index('@', 1); tok, f = tok[:i], tok[i + 1:]; fx, fy = map(float, f.split(',')); at = self.rel(zid, fx, fy)
            ch, arg = tok[0], tok[2:] if tok[1:2] == ':' else None
            if at is None:
                cells = self.free(zid, wallside=ch in SOLID_DECOR)
                assert cells, ('room is full', zid, tok)
                at = self.rng.choice(cells)
            x, y = at
            self.put(x, y, ch)
            if ch == 'l': self.logs[(x, y)] = arg
            if ch == '$': self.assets[(x, y)] = arg.replace('_', ' ')

    # ---------------- output ----------------
    def zone_at(self, x, y):
        return next((z['id'] for z in self.zones[::-1] if z['x1'] <= x <= z['x2'] and z['y1'] <= y <= z['y2']), None)

    def check(self, start=None):
        """Every floor cell reachable from the start with every door open."""
        W, H = self.W, self.H
        s = start or next((x, y) for y in range(H) for x in range(W) if self.O[y][x] == '@')
        seen, todo = {s}, [s]
        while todo:
            x, y = todo.pop()
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if (nx, ny) not in seen and (self.G[ny][nx] == '.' or self.G[ny][nx] in DOORS):
                    seen.add((nx, ny)); todo.append((nx, ny))
        lost = [(x, y) for y in range(H) for x in range(W) if self.G[y][x] == '.' and (x, y) not in seen]
        assert not lost, ('unreachable floor', lost[:8])

    def doors_tex(self, secret_tex):
        out = []
        for y in range(self.H):
            for x in range(self.W):
                if self.G[y][x] == 'X':
                    side = next(self.G[y + dy][x + dx] for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if self.G[y + dy][x + dx] not in '.X')
                    out.append(dict(x=x, y=y, tex=secret_tex.get(side, 'crack_hull')))
        return out

    def write(self, out, secret_tex):
        self.check()
        logs = [dict(x=x, y=y, log=self.logs[(x, y)]) for y in range(self.H) for x in range(self.W) if self.O[y][x] == 'l']
        assets = [dict(x=x, y=y, name=self.assets[(x, y)]) for y in range(self.H) for x in range(self.W) if self.O[y][x] == '$']
        level = dict(w=self.W, h=self.H, geo=[''.join(r) for r in self.G], obj=[''.join(r) for r in self.O], zones=self.zones,
                     logs=logs, assets=assets, doors=self.doors_tex(secret_tex))
        json.dump(level, open(out, 'w'))
        return level

    def show(self):
        return '\n'.join(''.join(o if o != ' ' else g for g, o in zip(gr, orow)) for gr, orow in zip(self.G, self.O))
