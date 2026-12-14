"""Handritade leder och terränggrupper. Alla positioner anges i rutor."""
from collections import deque


def world_random(x, y, seed=0):
    n = x * 374761393 + y * 668265263 + seed * 1442695041
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0xFFFFFFFF) / 4294967296


class World:
    width, height = 64, 42
    start = (13, 25)

    def __init__(self):
        self.ground = {}
        self.objects = {}
        self.path([(0, 29), (8, 29), (12, 25), (19, 25), (26, 18),
                   (34, 18), (42, 24), (51, 24), (58, 30), (63, 30)])
        self.path([(18, 25), (23, 31), (32, 33), (39, 31), (45, 24)])
        self.path([(26, 18), (23, 14), (23, 10), (28, 5), (28, 0)])
        for y in range(self.height):
            for x in range(self.width):
                p = x, y
                if p in self.ground:
                    continue
                noise = world_random(x, y)
                def in_patch(cx, cy, rx, ry):
                    return ((x-cx)/rx)**2 + ((y-cy)/ry)**2 < 1

                if in_patch(43, 12, 7, 4) or in_patch(48, 10, 4.5, 3):
                    self.ground[p] = "water"
                elif (in_patch(13, 22, 4, 2.5) or in_patch(37, 15, 4, 2)
                      or in_patch(47, 29, 5, 3)):
                    self.ground[p] = "tall_grass"
                elif in_patch(14, 20, 6, 3) or in_patch(36, 27, 5, 3):
                    if noise < .7:
                        self.ground[p] = "flowers"
                elif any(in_patch(*area) for area in [
                    (7, 8, 10, 7), (15, 10, 5, 5), (4, 39, 12, 6),
                    (32, 8, 3, 4), (57, 18, 7, 6), (49, 38, 12, 5),
                    (7, 22, 3.4, 2.5), (19, 31, 2.7, 2)
                ]):
                    if noise < .38:
                        self.objects[p] = "tree"
                    elif noise < .46:
                        self.objects[p] = "bush"
                elif (in_patch(34, 23, 3.5, 2) or in_patch(55, 6, 5, 3)
                      or in_patch(16, 29, 2, 1.5)):
                    if noise < .45:
                        self.objects[p] = "rock"

        # Öppna eventuella avskilda fickor i dungarna.
        reached = self.reachable()
        for y in range(self.height):
            for x in range(self.width):
                if self.walkable((x, y)) and (x, y) not in reached:
                    xx = x
                    while xx >= 0 and (xx, y) not in reached:
                        self.objects.pop((xx, y), None)
                        xx -= 1
        if len(self.reachable()) != sum(self.walkable((x, y))
                for y in range(self.height) for x in range(self.width)):
            raise ValueError("Kartan innehåller ett avskilt område")

    def path(self, points):
        for (x, y), (ex, ey) in zip(points, points[1:]):
            steps = max(abs(ex-x), abs(ey-y))
            for i in range(steps+1):
                xx = round(x + (ex-x)*i/steps)
                yy = round(y + (ey-y)*i/steps)
                for dy in (0, 1):
                    for dx in (0, 1):
                        if xx+dx < self.width and yy+dy < self.height:
                            self.ground[xx+dx, yy+dy] = "path"

    def walkable(self, p):
        x, y = p
        return (0 <= x < self.width and 0 <= y < self.height
                and p not in self.objects and self.ground.get(p) != "water")

    def reachable(self):
        seen = {self.start}
        queue = deque(seen)
        while queue:
            x, y = queue.popleft()
            for p in ((x+1,y), (x-1,y), (x,y-1), (x,y+1)):
                if p not in seen and self.walkable(p):
                    seen.add(p)
                    queue.append(p)
        return seen
