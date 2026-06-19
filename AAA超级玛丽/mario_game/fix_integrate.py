import re

with open("D:\\AAA超级玛丽\\mario_game\\super_mario.py","r",encoding="utf-8") as f:
    txt = f.read()

# Find places to insert plant integration
lines = txt.split(chr(10))

# 1. Add self.plants in Game.__init__() after enemy init
# Look for: 'for c,r in[(22,11.5),...'
# Insert after the loop
mods = 0
for i in range(len(lines)):
    if 'self.enemies.append(Enemy(c,r,self.sprites))' in lines[i]:
        lines.insert(i+1, '  self.plants=[Plant(48,8,self.sprites),Plant(56,8,self.sprites),Plant(136,8,self.sprites)]')
        mods += 1
        break

# 2. Add plant update in Game.run() after enemy update
for i in range(len(lines)):
    if 'if e2.update(self.tiles,self.player,self.camera.x,dt):self.enemies.remove(e2)' in lines[i]:
        lines.insert(i+1, '    for p in self.plants:p.update(dt)')
        lines.insert(i+2, '    for p in self.plants:')
        lines.insert(i+3, '     if p.collide(self.player):self.player.die()')
        mods += 1
        break

# 3. Add plant render in Game._render() after enemy render
for i in range(len(lines)):
    if 'for e in self.enemies:e.render(self.screen,cx,0)' in lines[i]:
        lines.insert(i+1, '  for p in self.plants:p.render(self.screen,cx,0)')
        mods += 1
        break

txt = chr(10).join(lines)

with open("D:\\AAA超级玛丽\\mario_game\\super_mario.py","w",encoding="utf-8") as f:
    f.write(txt)

import ast
ast.parse(txt)
print("Integrations:", mods, "Syntax OK")
