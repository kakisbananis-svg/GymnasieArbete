from collections import deque


class Player:
    def __init__(self, start):
        self.cell = self.origin = start
        self.progress = 1.0
        self.facing = "right"
        self.held = {}
        self.taps = deque()

    def press(self, key, direction):
        if key not in self.held:
            self.held[key] = direction
            self.taps.append(direction)

    def release(self, key):
        self.held.pop(key, None)

    def update(self, dt, world, running, on_arrival=None):
        distance = dt * 4 * (1.7 if running else 1)
        while distance > 0:
            if self.progress == 1:
                if self.taps:
                    dx, dy = self.taps.popleft()
                elif self.held:
                    dx, dy = self.held[next(reversed(self.held))]
                else:
                    break
                if dx:
                    self.facing = "right" if dx > 0 else "left"
                target = self.cell[0] + dx, self.cell[1] + dy
                if not world.walkable(target):
                    break
                self.origin, self.cell = self.cell, target
                self.progress = 0
            amount = min(distance, 1 - self.progress)
            self.progress += amount
            distance -= amount
            if self.progress == 1 and on_arrival and on_arrival(self.cell):
                self.held.clear()
                self.taps.clear()
                break

    @property
    def visual(self):
        return tuple(a + (b-a)*self.progress for a, b in zip(self.origin, self.cell))
