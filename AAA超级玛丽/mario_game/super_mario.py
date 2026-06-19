"""
SUPER MARIO BROS - WORLD 1-1
Per-frame key.get_pressed() jump. No event-loop dependency.
Land + hold jump = instant continuous re-jump. dt-based physics.
"""
import pygame, sys
SW,SH=800,600;T=48;FPS=60
GRAV=0.6;JV=-16.0;JVC=-3.0;MF=10.0;WS=4.5;SB=-7.0;GO_MS=1800
SKY=(92,148,252);W=(255,255,255);B=(0,0,0)
_=".";G="G";g_="g";BR="B";Q="Q";q_="q";P="P";p_="p";L="[";R="]";F="F";f_="f";C="C"

class Tile:
 def __init__(self,c,r,t):
  self.col=c;self.row=r;self.type=t
  self.x=c*T;self.y=r*T
  self.r=pygame.Rect(self.x,self.y,T,T)
  self.u=False;self.brk=False;self.bn=0;self.by=0
 def tick(self):
  if self.bn>0:
   self.bn-=1
   if self.bn>6:self.by=-5
   else:self.by=0
   if self.type in(Q,q_):self.u=True
  else:self.by=0
 def bump(self):
  if self.brk:return
  if self.type==BR:self.brk=True;self.bn=12
  elif self.type in(Q,q_):self.bn=12

class Sprites:
 def __init__(self):self.d={}
 def _px(self,s,x,y,c):
  if 0<=x<s.get_width()and 0<=y<s.get_height():s.set_at((x,y),c)
 def _rect(self,s,x,y,w,h,c):
  for dy in range(h):
   for dx in range(w):self._px(s,x+dx,y+dy,c)
 def get(self,k):return self.d.get(k)
 def build(self):
  self._tiles();self._mario_small();self._mario_big()
  self._enemies();self._items();self._bg();self._objects()
  return self.d
 def _tiles(self):
  s=pygame.Surface((T,T));s.fill((132,88,40))
  for i in(0,24):
   pygame.draw.line(s,(100,60,20),(i,0),(i,23),2)
   pygame.draw.line(s,(100,60,20),(0,i),(23,i),2)
   pygame.draw.line(s,(100,60,20),(i,24),(i,47),2)
   pygame.draw.line(s,(150,110,50),(0,24+i),(47,24+i),2)
  self.d["g"]=s
  s=pygame.Surface((T,T));s.fill((180,100,44))
  pygame.draw.lines(s,(220,180,60),1,[(2,2),(45,2),(45,45),(2,45)],2)
  pygame.draw.line(s,(220,180,60),(24,2),(24,23),2)
  pygame.draw.line(s,(220,180,60),(2,24),(23,24),2)
  s.set_at((24,24),(180,100,44))
  self.d["b"]=s
  s=pygame.Surface((T,T));s.fill((200,164,44))
  pygame.draw.rect(s,(220,200,80),(1,1,46,46),2)
  for p in[(18,11),(21,8),(26,8),(29,11),(29,14),(24,17),(24,22),(18,22)]:
   self._rect(s,p[0],p[1],3,3,W)
  self.d["q"]=s
  s=pygame.Surface((T,T));s.fill((120,80,40))
  pygame.draw.rect(s,(100,60,20),(2,2,44,44),2)
  self.d["u"]=s
  s=pygame.Surface((T,T));s.fill((0,180,80))
  pygame.draw.rect(s,(0,220,100),(4,12,44,36))
  pygame.draw.rect(s,(0,140,60),(0,12,48,36),2)
  pygame.draw.line(s,(0,220,100),(4,12),(4,47),4)
  self.d["ptl"]=s
  s=pygame.Surface((T,T));s.fill((0,180,80))
  pygame.draw.rect(s,(0,220,100),(0,12,44,36))
  pygame.draw.rect(s,(0,140,60),(0,12,48,36),2)
  self.d["ptr"]=s
  for k,h1,h2 in[("pbl",(0,200,90),(0,120,50)),("pbr",(0,120,50),(0,200,90))]:
   s=pygame.Surface((T,T));s.fill((0,160,70))
   pygame.draw.line(s,h1,(0,0),(0,47),4)
   pygame.draw.line(s,h2,(T-1,0),(T-1,T-1),1)
   self.d[k]=s

 def _mario_body(self,s,ox,oy):
  for x in range(ox+9,ox+39):
   for y in range(oy,oy+9):self._px(s,x,y,(200,50,50))
  for x in range(ox+12,ox+36):
   for y in range(oy+6,oy+18):self._px(s,x,y,(255,200,150))
  self._px(s,ox+24,oy+12,B);self._px(s,ox+27,oy+12,B)
  for x in range(ox+9,ox+39):
   for y in range(oy+18,oy+28):self._px(s,x,y,(200,50,50))
  for x in range(ox+3,ox+12):
   for y in range(oy+21,oy+28):self._px(s,x,y,(200,50,50))
  for x in range(ox+36,ox+45):
   for y in range(oy+21,oy+28):self._px(s,x,y,(200,50,50))
  for x in range(ox+9,ox+39):
   for y in range(oy+28,oy+39):self._px(s,x,y,(50,50,200))
  for x in range(ox+6,ox+12):
   for y in range(oy+28,oy+39):self._px(s,x,y,(50,50,200))
  for x in range(ox+36,ox+42):
   for y in range(oy+28,oy+39):self._px(s,x,y,(50,50,200))
  self._px(s,ox+15,oy+31,(200,200,50));self._px(s,ox+33,oy+31,(200,200,50))

 def _mario_small(self):
  s=pygame.Surface((T,T),pygame.SRCALPHA)
  self._mario_body(s,0,0)
  for x in range(6,18):
   for y in range(39,48):self._px(s,x,y,(100,60,20))
  for x in range(30,42):
   for y in range(39,48):self._px(s,x,y,(100,60,20))
  self.d["ms_s"]=s
  w1=s.copy()
  for x in range(3,15):
   for y in range(39,48):self._px(w1,x,y,(100,60,20))
  for x in range(30,42):
   for y in range(39,45):self._px(w1,x,y,(100,60,20))
  for x in range(30,42):self._px(w1,x,45,(200,50,50))
  for x in range(31,40):self._px(w1,x,46,(200,50,50))
  self._px(w1,31,47,(200,50,50));self._px(w1,32,47,(200,50,50))
  self.d["ms_w1"]=w1
  w2=s.copy()
  for x in range(6,15):
   for y in range(39,48):self._px(w2,x,y,(100,60,20))
  for x in range(33,45):
   for y in range(39,48):self._px(w2,x,y,(100,60,20))
  for x in range(3,15):self._px(w2,x,45,(200,50,50))
  for x in range(4,14):self._px(w2,x,46,(200,50,50))
  self._px(w2,4,47,(200,50,50));self._px(w2,5,47,(200,50,50))
  self.d["ms_w2"]=w2
  j=s.copy()
  for x in range(6,18):
   for y in range(30,45):self._px(j,x,y,(100,60,20))
  for x in range(30,42):
   for y in range(30,45):self._px(j,x,y,(100,60,20))
  for x in range(3,18):self._px(j,x,44,(200,50,50))
  for x in range(30,45):self._px(j,x,44,(200,50,50))
  self.d["ms_j"]=j

 def _mario_big(self):
  H=T*2;s=pygame.Surface((T,H),pygame.SRCALPHA)
  for x in range(9,39):
   for y in range(0,12):self._px(s,x,y,(200,50,50))
  for x in range(12,36):
   for y in range(12,28):self._px(s,x,y,(255,200,150))
  self._px(s,24,18,B);self._px(s,27,18,B)
  for x in range(9,39):
   for y in range(28,46):self._px(s,x,y,(200,50,50))
  for x in range(3,12):
   for y in range(34,46):self._px(s,x,y,(200,50,50))
  for x in range(36,45):
   for y in range(34,46):self._px(s,x,y,(200,50,50))
  for x in range(9,39):
   for y in range(46,66):self._px(s,x,y,(50,50,200))
  for x in range(6,12):
   for y in range(46,66):self._px(s,x,y,(50,50,200))
  for x in range(36,42):
   for y in range(46,66):self._px(s,x,y,(50,50,200))
  self._px(s,15,52,(200,200,50));self._px(s,33,52,(200,200,50))
  for x in range(3,18):
   for y in range(66,H):self._px(s,x,y,(100,60,20))
  for x in range(30,45):
   for y in range(66,H):self._px(s,x,y,(100,60,20))
  self.d["mb_s"]=s
  w1=s.copy()
  for x in range(3,15):
   for y in range(66,90):self._px(w1,x,y,(100,60,20))
  for x in range(30,45):
   for y in range(66,84):self._px(w1,x,y,(100,60,20))
  for x in range(30,45):
   for y in range(84,86):self._px(w1,x,y,(200,50,50))
  for x in range(31,42):
   self._px(w1,x,86,(200,50,50));self._px(w1,x,87,(200,50,50))
  self._px(w1,33,88,(200,50,50));self._px(w1,34,88,(200,50,50))
  self.d["mb_w1"]=w1
  w2=s.copy()
  for x in range(3,15):
   for y in range(66,84):self._px(w2,x,y,(100,60,20))
  for x in range(3,15):
   for y in range(84,86):self._px(w2,x,y,(200,50,50))
  for x in range(4,14):
   self._px(w2,x,86,(200,50,50));self._px(w2,x,87,(200,50,50))
  self._px(w2,5,88,(200,50,50));self._px(w2,6,88,(200,50,50))
  for x in range(30,45):
   for y in range(66,H):self._px(w2,x,y,(100,60,20))
  self.d["mb_w2"]=w2
  bj=s.copy()
  for x in range(9,39):
   for y in range(60,66):self._px(bj,x,y,(200,50,50))
  for x in range(9,18):
   for y in range(66,72):self._px(bj,x,y,(200,50,50))
  for x in range(30,39):
   for y in range(66,72):self._px(bj,x,y,(200,50,50))
  for x in range(3,18):
   for y in range(72,H):self._px(bj,x,y,(100,60,20))
  for x in range(30,45):
   for y in range(72,H):self._px(bj,x,y,(100,60,20))
  self.d["mb_j"]=bj

 def _enemies(self):
  s=pygame.Surface((T,T),pygame.SRCALPHA)
  for x in range(0,T):
   for y in range(3,28):self._px(s,x,y,(180,120,60))
  for x in range(4,T-4):
   for y in range(28,40):self._px(s,x,y,(180,120,60))
  for x in range(10,T-10):
   for y in range(0,5):self._px(s,x,y,(180,120,60))
  self._rect(s,10,8,6,6,W);self._px(s,13,10,B)
  self._rect(s,T-16,8,6,6,W);self._px(s,T-13,10,B)
  for x in range(9,18):self._px(s,x,4,(100,60,20))
  for x in range(T-17,T-8):self._px(s,x,4,(100,60,20))
  for x in range(3,18):
   for y in range(40,T):self._px(s,x,y,(200,140,80))
  for x in range(T-17,T-2):
   for y in range(40,T):self._px(s,x,y,(200,140,80))
  self.d["goom"]=s
  s=pygame.Surface((T,T//2),pygame.SRCALPHA)
  for x in range(0,T):
   for y in range(0,12):self._px(s,x,y,(180,120,60))
  for x in range(4,T-4):
   for y in range(12,18):self._px(s,x,y,(180,120,60))
  self._rect(s,10,6,5,5,W);self._px(s,13,8,B)
  self._rect(s,T-16,6,5,5,W);self._px(s,T-13,8,B)
  self.d["goom_d"]=s

 def _items(self):
  s=pygame.Surface((T,T),pygame.SRCALPHA)
  for x in range(15,33):
   for y in range(27,T):self._px(s,x,y,(240,220,180))
  for x in range(0,T):
   for y in range(0,30):self._px(s,x,y,(200,50,50))
  for x in range(3,T-3):
   for y in range(0,30):self._px(s,x,y,(200,50,50))
  for sx,sy in[(9,9),(18,6),(30,9),(15,18),(27,18),(39,9),(6,18),(36,18)]:
   for dx in range(-3,4):
    for dy in range(-3,4):self._px(s,sx+dx,sy+dy,W)
  for x in[15,16,17,18,27,28,29,30]:self._px(s,x,30,B)
  self.d["msh"]=s
  s=pygame.Surface((T,T),pygame.SRCALPHA)
  for x in range(21,27):
   for y in range(24,T):self._px(s,x,y,(0,200,0))
  for x in range(6,T-6):
   for y in range(6,30):self._px(s,x,y,(255,100,100))
  for x in range(12,T-12):
   for y in range(6,30):self._px(s,x,y,(255,100,100))
  for x in range(18,30):
   for y in range(12,24):self._px(s,x,y,(255,200,50))
  self.d["flw"]=s
  s=pygame.Surface((T,T),pygame.SRCALPHA)
  for x in range(6,T-6):
   for y in range(6,T-6):self._px(s,x,y,(255,200,0))
  for x in range(0,T):
   for y in range(0,T):
    dx,dy=abs(x-24),abs(y-24)
    if dx+dy>36 or(dx<6 and dy<6):self._px(s,x,y,(0,0,0,0))
  self.d["star"]=s
  s=pygame.Surface((T//2,T),pygame.SRCALPHA)
  for x in range(0,T//2):
   for y in range(0,T):
    dx,dy=x-12,y-24
    if dx*dx*2+dy*dy<144:self._px(s,x,y,(255,200,50))
  self.d["coin"]=s

 def _bg(self):
  s=pygame.Surface((T*3,T*3//2),pygame.SRCALPHA)
  for cx,cy in[(24,48),(48,36),(72,30),(96,36),(120,48)]:
   for dx in range(-24,25):
    for dy in range(-18,19):
     if dx*dx+dy*dy*2<400:self._px(s,cx+dx,cy+dy+6,W)
  self.d["cld"]=s
  s=pygame.Surface((T*3,T),pygame.SRCALPHA)
  for cx in[24,48,72,96,120]:
   for dx in range(-18,19):
    for dy in range(-12,13):
     if dx*dx*2+dy*dy*2<144:self._px(s,cx+dx,36+dy,(80,200,40))
  self.d["bush"]=s
  s=pygame.Surface((T*5,T*2),pygame.SRCALPHA)
  for cx in range(120):
   for dx in range(-cx,cx+1):
    for dy in range(-36,3):
     if dx*dx//4+dy*dy<36:self._px(s,120+dx,84+dy,(120,200,80))
  self.d["hill"]=s

 def _objects(self):
  s=pygame.Surface((T,T*10),pygame.SRCALPHA)
  for x in range(18,30):
   for y in range(0,T*10):self._px(s,x,y,(180,180,180))
  for x in range(12,36):
   for y in range(0,18):
    dx,dy=x-24,y-6
    if dx*dx+dy*dy<144:self._px(s,x,y,(200,200,50))
  self.d["pole"]=s
  s=pygame.Surface((T,T),pygame.SRCALPHA)
  for x in range(6,36):
   for y in range(3,24):self._px(s,x,y,(0,200,80))
  for x in range(24,36):
   for y in range(24,42):self._px(s,x,y,(0,200,80))
  self.d["flag"]=s
  s=pygame.Surface((T*3,T*3),pygame.SRCALPHA)
  for x in range(24,120):
   for y in range(60,144):self._px(s,x,y,(200,180,150))
  for x in range(24,120):self._px(s,x,60,(160,140,110));self._px(s,x,143,(160,140,110))
  for y in range(60,144):self._px(s,24,y,(160,140,110));self._px(s,119,y,(160,140,110))
  for x in range(54,90):
   for y in range(24,60):self._px(s,x,y,(200,180,150))
  for x in range(48,96):
   for y in range(12,30):self._px(s,x,y,(200,180,150))
  for bx in[48,60,72,84]:
   for y in range(6,18):
    self._px(s,bx,y,(200,180,150));self._px(s,bx+1,y,(200,180,150))
  for x in range(60,84):
   for y in range(108,144):self._px(s,x,y,(80,60,40))
  for x in range(63,81):self._px(s,x,105,(80,60,40))
  for wx,wy in[(36,84),(108,84),(66,48)]:
   for x in range(wx-6,wx+8):
    for y in range(wy-6,wy+8):
     if abs(x-wx)<5 or abs(y-wy)<5:self._px(s,x,y,(100,100,200))
  self.d["castle"]=s
  # plant (piranha plant) 48x48
  s=pygame.Surface((T,T),pygame.SRCALPHA)
  # stem
  for x in range(18,30):
   for y in range(30,48):self._px(s,x,y,(0,160,60))
  # head body
  for x in range(0,48):
    for y in range(0,34):
      dx,dy = x-24, y-18
      if dx*dx + dy*dy < 340: self._px(s,x,y,(0,200,80))
      elif dx*dx + dy*dy < 400: self._px(s,x,y,(0,160,60))
  # eyes white
  self._rect(s,12,12,8,8,W);self._px(s,15,14,B);self._px(s,16,14,B)
  self._rect(s,28,12,8,8,W);self._px(s,31,14,B);self._px(s,32,14,B)
  # mouth red
  for x in range(14,34):
    for y in range(26,30): self._px(s,x,y,(200,50,50))
  for x in range(16,32):
    for y in range(30,32): self._px(s,x,y,(180,40,40))
  # teeth white
  self.d["plant"]=s

COLS,ROWS=212,15
def build_level():
 g=[["." for _ in range(COLS)] for _ in range(ROWS)]
 def sc(c,r,ch):
  if 0<=c<COLS and 0<=r<ROWS:g[r][c]=ch
 def pipe(col,h):
  top=12-h
  for r in range(top,12):
   sc(col,r,P if r==top else L)
   sc(col+1,r,p_ if r==top else R)
 for c in range(COLS):
  g[12][c]=G;g[13][c]=g_;g[14][c]=g_
 for gc in set(range(60,63))|set(range(110,113))|set(range(195,COLS)):
  g[12][gc]="."
 sc(16,9,Q);sc(20,9,q_)
 for c in[21,22,23]:sc(c,9,BR)
 for c in[24,25,26,27]:sc(c,9,Q)
 for c in[28,29]:sc(c,9,BR)
 for c in[30,31]:sc(c,9,BR)
 pipe(32,2)
 for c in[35,36,37]:sc(c,9,Q)
 pipe(40,3)
 for c in[44,45,46]:sc(c,9,Q)
 pipe(48,4);pipe(56,4)
 for c in[58,59]:sc(c,9,BR)
 for c in[63,64,65]:sc(c,9,BR)
 for h in range(4):
  for c in range(71,75-h):sc(c,11-h,BR)
 for c in[80,81,82,83,84]:sc(c,9,Q)
 for h in range(4):
  for c in range(78,82+h):sc(c,11-h,BR)
 for h in range(4):
  for c in range(85,89-h):sc(c,11-h,BR)
 for c in[91,92,93]:sc(c,9,BR)
 for c in[96,97,98]:sc(c,9,BR)
 for c in[100,101,102]:sc(c,9,Q)
 for h in range(8):
  for c in range(106,114-h):sc(c,11-h,BR)
 for c in[107,108]:sc(c,9,Q)
 pipe(122,2);pipe(128,3);pipe(136,4);pipe(144,2)
 for h in range(4):sc(168+h,11-h,BR)
 for c in[202,203]:sc(c,11,BR);sc(c,10,BR)
 for c in[204,205]:sc(c,11,BR)
 sc(208,0,F);sc(208,1,F)
 for r in range(2,12):sc(208,r,f_)
 for r in range(9,12):sc(210,r,C);sc(211,r,C)
 for r in[7,8]:sc(210,r,C);sc(211,r,C)
 tiles=[]
 for r in range(ROWS):
  for c in range(COLS):
   if g[r][c]!=".":tiles.append(Tile(c,r,g[r][c]))
 return tiles

class Player:
 def __init__(self,sprites):
  self.sprites=sprites;self.reset()
 def reset(self):
  self.x,self.y=3*T,11*T
  self.vx=0.0;self.vy=0.0;self.w=self.h=T
  self.r=pygame.Rect(self.x,self.y,self.w,self.h)
  self.big=False;self.on_grnd=False;self.facing=1
  self.dead=False;self.alive=True;self.win=False
  self.score=0;self.coins=0;self.inv=0;self.af=0;self.at=0
  self._jmp=0  # 0=not held, 1=held

 def _sn(self):
  if self.dead:return"ms_j"if not self.big else"mb_j"
  if self.win:return"ms_s"if not self.big else"mb_s"
  p="mb"if self.big else"ms"
  if not self.on_grnd:return p+"_j"
  if abs(self.vx)>0.3:
   self.at+=1
   if self.at>4:self.at=0;self.af+=1
   i=self.af%3
   if i==0:return p+"_s"
   return p+"_w1"if i==1 else p+"_w2"
  self.af=0;return p+"_s"

 def die(self):
  if self.inv>0 or self.dead:return
  if self.big:
   self.big=False;self.w=self.h=T
   self.r.h=T;self.r.y+=T;self.inv=90;return
  self.dead=True;self.alive=False;self.vy=-12.0;self.vx=0

 def update(self,tiles,dt):
  """Per-frame jump (key.get_pressed()), dt physics. No event-loop dependency."""
  if self.dead:
   self.vy+=GRAV*dt*60;self.r.y+=self.vy*dt*60
   return self.r.y>ROWS*T+T
  if self.win:self.r.x+=1*dt*60;return

  keys=pygame.key.get_pressed()

  # ---- horizontal movement ----
  self.vx=0
  if keys[pygame.K_LEFT]:self.vx=-WS;self.facing=-1
  if keys[pygame.K_RIGHT]:self.vx=WS;self.facing=1

  # ---- X axis ----
  self.r.x+=self.vx*dt*60
  for t in tiles:
   if t.brk:continue
   if self.r.colliderect(t.r):
    if self.vx>0:self.r.right=t.r.left
    elif self.vx<0:self.r.left=t.r.right

  # ---- Y axis ----
  if not self.on_grnd:
   self.vy+=GRAV*dt*60
   if self.vy>MF:self.vy=MF
  self.r.y+=self.vy*dt*60
  self.on_grnd=False
  for t in tiles:
   if t.brk:continue
   if self.r.colliderect(t.r):
    if self.vy>=0:
     self.r.bottom=t.r.top;self.vy=0;self.on_grnd=True
    else:
     self.r.top=t.r.bottom;self.vy=0
     if t.type in(BR,Q,q_):t.bump()
     if t.type==BR and self.big:t.brk=True
     if t.type in(Q,q_)and t.u:self.score+=200;self.coins+=1

  # ---- JUMP after Y collision (same-frame) ----
  jump_hit=keys[pygame.K_SPACE]or keys[pygame.K_UP]
  if jump_hit and self.on_grnd:
   self.vy=JV;self.on_grnd=False;self._jmp=1
  if self._jmp and not jump_hit:
   if self.vy<JVC:self.vy=JVC
   self._jmp=0
  self._jmp=1 if jump_hit else 0
  if self.r.y>ROWS*T+T:self.die()
  if self.inv>0:self.inv-=1

 def render(self,screen,cx,cy):
  if self.inv>0 and(self.inv//4)%2==0:return
  spr=self.sprites.get(self._sn())or self.sprites.get("ms_s")
  if not spr:return
  if self.facing<0:spr=pygame.transform.flip(spr,True,False)
  screen.blit(spr,(self.r.x-cx,self.r.y-cy))

class Enemy:
 def __init__(self,col,row,sprites):
  self.sprites=sprites
  self.x=col*T;self.y=row*T;self.vx=-1.5;self.vy=0.0
  self.r=pygame.Rect(self.x,self.y,T,T);self.alive=True
  self.stomped=False;self.dn=0;self.dir=-1;self.act=False
 def stomp(self):
  self.stomped=True;self.alive=False;self.dn=30
  self.r.h=T//2;self.r.y+=T//2
 def update(self,tiles,player,cx,dt):
  if not self.alive:
   if self.stomped:self.dn-=1;return self.dn<=0
   return True
  if self.x<cx+SW+T*2:self.act=True
  if not self.act:return False
  self.vy+=GRAV*dt*60
  if self.vy>MF:self.vy=MF
  self.r.x+=self.vx*self.dir*dt*60
  for t in tiles:
   if t.brk:continue
   if self.r.colliderect(t.r):
    if self.vx*self.dir>0:self.r.right=t.r.left
    else:self.r.left=t.r.right
    self.dir*=-1;break
  self.r.y+=self.vy*dt*60
  for t in tiles:
   if t.brk:continue
   if self.r.colliderect(t.r):
    if self.vy>0:self.r.bottom=t.r.top;self.vy=0
    elif self.vy<0:self.r.top=t.r.bottom;self.vy=0

   # ---- edge detection ----
   chk=pygame.Rect(self.r.right if self.dir>0 else self.r.left-4,self.r.bottom+2,4,4)
   og=any(t.type==G and t.r.colliderect(chk)for t in tiles)
  if not og:self.dir*=-1
  if self.r.y>ROWS*T+T:return True
  if player and not player.dead and self.r.colliderect(player.r):
   if player.vy>0 and player.r.bottom-self.r.top<T//2:
    self.stomp();player.vy=SB;player.score+=100
   elif player.inv==0:player.die()
  return False
 def render(self,screen,cx,cy):
  if not self.alive and self.stomped:
   spr=self.sprites.get("goom_d")
   if spr:screen.blit(spr,(self.r.x-cx,self.r.y-cy));return
  if not self.act:return
  spr=self.sprites.get("goom")
  if spr:
   if self.dir>0:spr=pygame.transform.flip(spr,True,False)
   screen.blit(spr,(self.r.x-cx,self.r.y-cy))

class Camera:
 def __init__(self,lw):self.x=0;self.mx=max(0,lw-SW)
 def update(self,p):
  t=p.r.centerx-SW//3
  if t>self.x:self.x=t
  self.x=max(0,min(self.x,self.mx))
 def reset(self):self.x=0

class Plant:
 def __init__(self,col,top,sprites):
  self.sprites=sprites;self.col=col;self.top_row=top
  self.x=col*T;self.y=top*T
  self.r=pygame.Rect(self.x,self.y,T,T)
  self.phase='rising';self.ph=0;self.off=0
 def update(self,dt):
  if self.phase=='rising':
   self.off+=2*dt*60
   if self.off>=T:self.off=T;self.phase='up';self.ph=0
  elif self.phase=='up':
   self.ph+=1
   if self.ph>40:self.phase='sinking'
  elif self.phase=='sinking':
   self.off-=2*dt*60
   if self.off<=0:self.off=0;self.phase='down';self.ph=0
  elif self.phase=='down':
   self.ph+=1
   if self.ph>50:self.phase='rising'
  self.r.y=self.top_row*T-self.off
 def render(self,screen,cx,cy):
  if self.off<=0:return
  spr=self.sprites.get('plant')
  if not spr:return
  ch=min(self.off,T)
  screen.blit(pygame.transform.scale(spr,(T,int(ch))),(self.x-cx,self.top_row*T-int(ch)-cy))
 def collide(self,player):
  return self.off>0 and self.r.colliderect(player.r) and player.inv==0

class Game:
 def __init__(self):
  pygame.init()
  self.screen=pygame.display.set_mode((SW,SH))
  pygame.display.set_caption("Super Mario Bros - World 1-1")
  self.clock=pygame.time.Clock()
  self.font=pygame.font.Font(None,28)
  self.bfont=pygame.font.Font(None,56)
  self.sprites=Sprites().build()
  self.tiles=build_level()
  self.player=Player(self.sprites)
  self.enemies=[]
  for c,r in[(22,11.5),(42,11.5),(52,11.5),(83,11.5),(100,11.5),(120,11.5),(152,11.5),(160,11.5)]:
   self.enemies.append(Enemy(c,r,self.sprites))
  self.plants=[Plant(48,8,self.sprites),Plant(56,8,self.sprites),Plant(136,8,self.sprites)]
  self.camera=Camera(COLS*T);self.state="play";self.dc=0;self.wc=0

 def restart(self):
  self.player.reset();self.camera.reset();self.enemies.clear()
  for c,r in[(22,11.5),(42,11.5),(52,11.5),(83,11.5),(100,11.5),(120,11.5),(152,11.5),(160,11.5)]:
   self.enemies.append(Enemy(c,r,self.sprites))
  for t in self.tiles:t.u=False;t.brk=False;t.bn=0;t.by=0
  self.state="play";self.dc=0;self.wc=0

 def run(self):
  run=True
  while run:
   dt=self.clock.tick(FPS)/1000.0
   # Event loop: only QUIT and RESTART. NO JUMP.
   for e in pygame.event.get():
    if e.type==pygame.QUIT:run=False
    if e.type==pygame.KEYDOWN:
     if e.key==pygame.K_ESCAPE:run=False
     if self.state in("over","win"):
      if e.key in(pygame.K_r,pygame.K_SPACE):self.restart()
     if self.state=="play"and self.player.dead:
      if e.key in(pygame.K_r,pygame.K_SPACE):self.restart()
   # Update: jump is in Player.update() via key.get_pressed()
   if self.state=="play":
    r=self.player.update(self.tiles,dt)
    if r:self.state="over";self.dc=0
    for t in self.tiles:t.tick()
    for e2 in self.enemies[:]:
     if e2.update(self.tiles,self.player,self.camera.x,dt):self.enemies.remove(e2)
    for p in self.plants:p.update(dt)
    for p in self.plants:
     if p.collide(self.player):self.player.die()
    self.camera.update(self.player)
    if self.player.r.x<self.camera.x:self.player.r.x=self.camera.x
    for t in self.tiles:
     if t.type==F and self.player.r.colliderect(t.r):
      self.player.win=True;self.state="win";self.wc=4000;break
    if self.player.dead and not self.player.alive:
     self.dc+=dt*1000
     if self.dc>GO_MS:self.state="over"
   elif self.state=="win":self.wc-=dt*1000
   self._render()
  pygame.quit();sys.exit()

 def _render(self):
  cx=int(self.camera.x)
  self.screen.fill(SKY)
  for nm,pl in[("cld",[(20,2),(80,3),(140,2),(180,4)]),("bush",[(2,11),(50,11),(100,11),(150,11)]),("hill",[(0,12),(80,12),(160,12)])]:
   s=self.sprites.get(nm)
   if not s:continue
   for px,py in pl:self.screen.blit(s,(px*T-cx,py*T-s.get_height()+8))
  sm={G:"g",g_:"g",BR:"b",Q:"q",q_:"q","-":"u",P:"ptl",p_:"ptr",L:"pbl",R:"pbr",F:"pole",f_:"pole",C:"castle"}
  for t in self.tiles:
   if t.brk:continue
   sx,sy=t.x-cx,t.y+t.by
   if sx<-T or sx>SW or sy<-T or sy>SH:continue
   k=sm.get(t.type)
   if t.type in(Q,q_)and t.u and t.bn==0:k="u"
   s=self.sprites.get(k)if k else None
   if s:self.screen.blit(s,(sx,sy))
   else:
    fb={G:(132,88,40),g_:(100,60,20),BR:(180,100,44),Q:(200,164,44),q_:(200,164,44),"-":(120,80,40),P:(0,180,80),p_:(0,180,80),L:(0,160,70),R:(0,160,70),F:(180,180,180),f_:(180,180,180),C:(200,180,150)}
    pygame.draw.rect(self.screen,fb.get(t.type,(255,0,255)),(sx,sy,T,T))
  fg=self.sprites.get("flag")
  if fg:
   for t in self.tiles:
    if t.type==F:self.screen.blit(fg,(t.x-cx-8,t.y));break
  for e in self.enemies:e.render(self.screen,cx,0)
  for p in self.plants:p.render(self.screen,cx,0)
  self.player.render(self.screen,cx,0)
  sc=self.font.render("SCORE "+str(self.player.score),True,W)
  self.screen.blit(sc,(20,12))
  cn=self.sprites.get("coin")
  if cn:self.screen.blit(pygame.transform.scale(cn,(12,24)),(SW//2-40,10))
  cc=self.font.render("x "+("%02d"%self.player.coins),True,W)
  self.screen.blit(cc,(SW//2-20,12))
  self.screen.blit(self.font.render("WORLD",True,W),(SW//2+80,6))
  self.screen.blit(self.font.render("1-1",True,W),(SW//2+80,26))
  if self.state=="over":
   o=pygame.Surface((SW,SH),pygame.SRCALPHA);o.fill((0,0,0,160));self.screen.blit(o,(0,0))
   t=self.bfont.render("GAME OVER",True,W)
   self.screen.blit(t,(SW//2-t.get_width()//2,SH//2-40))
  if self.state=="win":
   o=pygame.Surface((SW,SH),pygame.SRCALPHA);o.fill((0,0,0,100));self.screen.blit(o,(0,0))
   t=self.bfont.render("LEVEL CLEAR!",True,W)
   self.screen.blit(t,(SW//2-t.get_width()//2,SH//2-40))
  pygame.display.flip()

if __name__=="__main__":Game().run()