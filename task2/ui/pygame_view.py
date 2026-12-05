import pygame as pg

from agents.registry import DEPTHS
from core.constants import BASE_INIT_HP, TANK_INIT_HP, Direction
from ui.sprites import base, bricks, ground_cover, projectile, steel, tank


SIZE = (1200, 728)
CELL = 50
NAVY = "#25334e"
TEXT = "#19212f"
MUTED = "#536074"
OUTLINE = "#9ca6b6"
PAPER = "#f6f7fa"
PANEL = {1: "#f9dfe3", 2: "#d6e7ff"}
ACCENT = {1: "#913143", 2: "#24588d"}
STEEL_SKIN = {(4,9), (4,10), (6,5), (6,6), (6,7), (8,2), (8,3)}
FOLIAGE = {(1,2), (1,3), (2,2), (3,9), (3,10), (5,0), (5,1),
           (7,11), (7,12), (9,2), (9,3), (10,10), (11,9), (11,10)}
METRICS = (("Nodes explored", "nodes_explored"), ("Cutoff events", "pruned_branches"),
           ("Time (ms)", "execution_time"), ("Requested depth", "requested_depth"),
           ("Completed depth", "completed_depth"), ("Explored depth", "explored_depth"))


class PygameView:
    def __init__(self, controller):
        self.controller = controller
        self.canvas = pg.Surface(SIZE)
        self.fonts = {}
        self.controls = {}
        self.menu = None
        self.menu_page = 0
        self.next_turn = 0
        self.closed = False

    def text(self, value, x, y, size=17, color=TEXT, bold=False, center=False):
        key = size, bold
        if key not in self.fonts:
            self.fonts[key] = pg.font.SysFont("segoeui,helvetica,arial", size, bold)
        glyph = self.fonts[key].render(str(value), True, color)
        rect = glyph.get_rect()
        if center:
            rect.center = x, y
        else:
            rect.midleft = x, y
        self.canvas.blit(glyph, rect)

    def panel(self, rect, color, edge=OUTLINE, radius=8):
        pg.draw.rect(self.canvas, color, rect, border_radius=radius)
        pg.draw.rect(self.canvas, edge, rect, 1, border_radius=radius)
        bounds = pg.Rect(rect)
        if bounds.height >= 40:
            pg.draw.rect(self.canvas, pg.Color(color).lerp("white", 0.52),
                         bounds.inflate(-4,-4), 1, border_radius=max(1,radius-2))

    def sprite(self, image, center, size):
        scaled = pg.transform.scale(image, size)
        self.canvas.blit(scaled, scaled.get_rect(center=center))

    def control(self, key, rect, label, color=PAPER, ink=TEXT, enabled=True, size=17):
        rect = pg.Rect(rect)
        self.panel(rect, color, OUTLINE if ink == TEXT else NAVY, 6)
        if key in ("start", "pause", "restart"):
            self.canvas.set_clip(rect.inflate(-4,-4))
            shine = pg.Color(color).lerp("white", 0.20)
            pg.draw.rect(self.canvas, pg.Color(color).lerp("white", 0.07),
                         (rect.x+2,rect.y+2,rect.w-4,rect.h//2-2),border_radius=4)
            pg.draw.line(self.canvas, shine, (rect.left+5,rect.top+2),(rect.right-6,rect.top+2),2)
            pg.draw.line(self.canvas, NAVY, (rect.left+5,rect.bottom-3),(rect.right-6,rect.bottom-3),2)
            self.canvas.set_clip(None)
            x,y = rect.x+28,rect.centery
            if label in ("Start","Resume"):
                pg.draw.polygon(self.canvas, ink, [(x-6,y-8),(x+8,y),(x-6,y+8)])
            elif label == "Pause":
                for dx in (-6,3):
                    pg.draw.rect(self.canvas, ink, (x+dx,y-8,5,16),border_radius=1)
            else:
                pg.draw.arc(self.canvas, ink, (x-9,y-9,18,18),0.5,5.9,3)
                pg.draw.polygon(self.canvas, ink, [(x+8,y-11),(x+9,y-3),(x+1,y-4)])
            self.text(label,rect.centerx+11,y,size,ink,True,True)
        else:
            self.text(label, *rect.center, size, ink, True, True)
        if enabled:
            self.controls[key] = rect

    def board(self, cell_size=(50, 46)):
        state = self.controller.state
        x, y = 43, 65
        w, h = cell_size
        self.panel((x-4,y-4,w*state.cols+8,h*state.rows+8), "#12151e", "#11141b", 5)
        for row in range(state.rows):
            for col in range(state.cols):
                cell = pg.Rect(x + col*w, y + row*h, w-1, h-1)
                self.canvas.fill(("#252833", "#282c38")[(row+col)%2], cell)
                hp = state.walls.get((row,col))
                if hp:
                    texture = steel if (row,col) in STEEL_SKIN else bricks
                    self.sprite(texture(hp), cell.center, cell.size)
                elif (row,col) in FOLIAGE:
                    self.sprite(ground_cover(bool(col % 2)), cell.center, cell.size)
        def center(piece):
            return x + piece.col*w + w//2, y + piece.row*h + h//2
        for pid in (1, 2):
            home, unit = state.bases[pid], state.tanks[pid]
            if home.hp:
                self.sprite(base(pid), center(home), (w-2,h-2))
            if unit.hp:
                hull = tank(pid, unit.direction)
                trimmed = hull.subsurface(hull.get_bounding_rect())
                self.sprite(trimmed, center(unit), trimmed.get_rect().fit((0,0,w-3,h-3)).size)
        for shot in state.bullets:
            image = projectile(shot.owner_id, shot.direction)
            self.sprite(image, center(shot), image.get_size())

    def player(self, pid, y):
        c = self.controller
        editing = c.mode == "setup"
        self.panel((716,y,470,112), PANEL[pid])
        self.sprite(tank(pid, Direction.UP), (765,y+54), (74,74))
        self.text(f"Player {pid}", 817,y+18,24,TEXT,True)
        self.text("AI",817,y+45,15,MUTED,True)
        self.control(("ai",pid),(842,y+31,205,29),c.selection_keys[pid],
                     enabled=editing, size=15)
        pg.draw.polygon(self.canvas, MUTED, [(1032,y+43),(1040,y+43),(1036,y+48)])
        self.text("Depth",1057,y+45,14,MUTED,True)
        builtin = c.selection_keys[pid] not in c.registry.external
        self.control(("minus",pid),(1102,y+33,21,25),"-",enabled=builtin and editing and c.depths[pid]>min(DEPTHS))
        self.text(c.depths[pid] if builtin else "—",1138,y+45,16,TEXT,True,True)
        self.control(("plus",pid),(1152,y+33,22,25),"+",enabled=builtin and editing and c.depths[pid]<max(DEPTHS))
        for label, current, maximum, dy in (("Tank", c.state.tanks[pid].hp,TANK_INIT_HP,72),
                                             ("Base", c.state.bases[pid].hp,BASE_INIT_HP,92)):
            self.text(label,817,y+dy,14,TEXT,True)
            bar = pg.Rect(867,y+dy-6,224,13)
            self.panel(bar,"#bcc6c7","#74868a",3)
            if current:
                fill = pg.Rect(bar.x+1,bar.y+1,int((bar.w-2)*current/maximum),11)
                pg.draw.rect(self.canvas,"#36ad30",fill,border_radius=3)
                pg.draw.line(self.canvas,"#73e34a",(fill.left+2,fill.top+2),(fill.right-3,fill.top+2),2)
            self.text(f"{current} / {maximum}",1104,y+dy,14,TEXT,True)

    def sidebar(self):
        c = self.controller
        self.control("start",(724,65,144,45),"Start","#087e19","white",c.mode=="setup",21)
        self.control("pause",(878,65,144,45),"Resume" if c.mode=="paused" else "Pause",
                     "#1556c3","white",c.mode in ("paused","running"),21)
        self.control("restart",(1032,65,154,45),"Restart","#424d62","white",True,21)
        self.player(1,124)
        self.player(2,239)
        self.panel((716,355,470,51),"#edf0f6")
        pid = c.state.current_player
        pg.draw.polygon(self.canvas, NAVY, [(731,362),(745,362),(740,370),(745,377),
                                           (731,377),(736,370)])
        pg.draw.polygon(self.canvas, "#efba62", [(734,365),(742,365),(738,370)])
        pg.draw.polygon(self.canvas, "#efba62", [(734,375),(742,375),(738,371)])
        self.text("Current turn",753,370,17,TEXT,True)
        active = c.mode not in ("finished","error")
        self.panel((861,358,91,24),PANEL[pid],PANEL[pid],5)
        self.text(f"Player {pid}" if active else "—",906,370,17,ACCENT[pid],True,True)
        self.text(f"Turns: {c.state.turn_count}",1002,370,15)
        self.text(f"Cycle: {1+c.state.turn_count//2}" if active else "Cycle: —",1100,370,15)
        last = "—" if not c.last_action else f"P{c.last_action[0]}  /  {c.last_action[1].name}"
        self.text(f"Last action:  {last}",730,393,14,MUTED)
        self.panel((716,415,470,192),"#edf0f6")
        pg.draw.circle(self.canvas,NAVY,(737,434),7,2)
        pg.draw.line(self.canvas,NAVY,(742,439),(750,447),3)
        self.text("Search statistics",761,434,20,TEXT,True)
        self.text("Last decision per player",935,435,14,MUTED)
        for pid, x in ((1,909),(2,1042)):
            self.canvas.fill(PANEL[pid],(x,451,132,20))
            self.text(f"Player {pid}",x+66,461,14,ACCENT[pid],True,True)
        for index,(label,attr) in enumerate(METRICS):
            y = 471+21*index
            self.canvas.fill(PAPER if index%2==0 else "#e6eaf2",(728,y,446,21))
            pg.draw.line(self.canvas,"#c2cad8",(728,y),(1173,y))
            for x in (909,1042):
                pg.draw.line(self.canvas,"#c2cad8",(x,y),(x,y+20))
            self.text(label,736,y+10,16,TEXT,True)
            for pid,x in ((1,975),(2,1108)):
                value = getattr(c.last_stats[pid],attr,None)
                if value is not None and attr=="execution_time":
                    value = f"{1000*value:.2f}"
                self.text("—" if value is None else value,x,y+10,16,TEXT,True,True)
        self.panel((716,618,470,97),"#edf0f6")
        for x in (735,749):
            pg.draw.circle(self.canvas,"#b38230",(x,639),5,2)
        pg.draw.polygon(self.canvas,"#e5a222",[(734,632),(750,632),(748,642),(742,646),(736,642)])
        self.canvas.fill("#a3772b",(740,643,4,4))
        self.canvas.fill("#a3772b",(737,647,10,2))
        self.text("Match result",762,639,21,TEXT,True)
        self.panel((730,658,442,43),"#d3d9e8","#b7c0d2",6)
        self.text(c.result[:52],951,679,18,TEXT,True,True)

    def draw(self):
        self.controls.clear()
        self.canvas.fill("#e3e7ef")
        self.canvas.fill(NAVY,(0,0,1200,50))
        self.sprite(tank(0,Direction.RIGHT),(82,25),(52,52))
        self.text("Tank Battle AI",132,24,32,"white",True)
        self.sprite(ground_cover(False), (504,25), (29,25))
        self.text("Foliage: no effect on movement, sight or shots",525,25,15,"white")
        self.sprite(steel(3), (868,25), (23,20))
        self.text("Steel skin: 3 HP",889,25,15,"white")
        self.control("quit",(1127,10,59,29),"Quit",NAVY,"white",size=15)
        self.board((CELL, CELL))
        self.sidebar()
        if self.menu is not None:
            keys = self.controller.registry.choices()
            start = self.menu_page * 10
            y = (124 if self.menu==1 else 239)+61
            for key in keys[start:start+10]:
                self.control(("select",key),(842,y,205,29),key,size=15)
                y += 29
            if len(keys) > 10:
                self.control("more",(842,y,205,29),"Next page",size=15)
        return self.canvas

    def click(self, point):
        c = self.controller
        target = next((key for key,rect in reversed(self.controls.items()) if rect.collidepoint(point)),None)
        menu, self.menu = self.menu, None
        if target == "quit":
            self.closed = True
        elif target == "more" and menu is not None:
            self.menu = menu
            self.menu_page = (self.menu_page+1) % ((len(c.registry.choices())+9)//10)
        elif target == "restart":
            c.restart()
            self.next_turn = 0
        elif target == "start":
            c.start()
        elif target == "pause":
            c.resume() if c.mode == "paused" else c.pause()
        elif isinstance(target, tuple):
            command, value = target
            if command == "ai":
                self.menu = value if menu != value else None
                self.menu_page = 0
            elif command == "select" and menu is not None:
                c.configure(menu,value,c.depths[menu])
            elif command in ("plus","minus"):
                c.configure(value,c.selection_keys[value],c.depths[value]+(1 if command=="plus" else -1))

    def frame(self, window, events, now):
        for event in events:
            if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
                self.closed = True
            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                self.click((event.pos[0]*SIZE[0]//window.get_width(),
                            event.pos[1]*SIZE[1]//window.get_height()))
                self.draw()
        if not self.closed and now >= self.next_turn:
            turn = self.controller.state.turn_count
            self.controller.step()
            if turn != self.controller.state.turn_count:
                self.next_turn = now+450
        window.blit(pg.transform.scale(self.draw(),window.get_size()),(0,0))
        pg.display.flip()


def run(controller):
    pg.display.init()
    pg.font.init()
    try:
        width,height = pg.display.get_desktop_sizes()[0]
        scale = min(1, width/SIZE[0], (height-64)/SIZE[1])
        window = pg.display.set_mode(tuple(int(n*scale) for n in SIZE))
        pg.display.set_caption("Tank Battle AI")
        view = PygameView(controller)
        view.draw()
        clock = pg.time.Clock()
        while not view.closed:
            view.frame(window,pg.event.get(),pg.time.get_ticks())
            clock.tick(30)
    finally:
        pg.quit()
