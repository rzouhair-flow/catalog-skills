import asyncio


class Budget:
    def __init__(self, ctx, limit, routes=1, per_route=None):
        self.per_route = per_route
        if per_route is not None and per_route < 1:
            raise ValueError("per-route width must be positive")
        self.limit = limit
        self.label = limit if limit > 0 else "auto"
        self.by_route = ctx.Array("i", routes, lock=False)
        self.route = 0
        self.counts = ctx.Array("i", [0, 0])

    def ceiling(self, work):
        return min(work, self.limit if self.limit > 0 else work, self.per_route or work)

    async def run(self, width, func, *args, **kwargs):
        if width < 1 or width != self.ceiling(width):
            raise ValueError("trial exceeds browser budget")
        # Acquire all slots for a width together, never hold a partial reservation.
        while True:
            with self.counts.get_lock():
                if (self.limit == -1 or self.counts[0] + width <= self.limit) and (
                    self.per_route is None or self.by_route[self.route] + width <= self.per_route
                ):
                    self.by_route[self.route] += width
                    self.counts[0] += width
                    self.counts[1] = max(self.counts[1], self.counts[0])
                    break
            await asyncio.sleep(0.1)
        try:
            return await func(*args, **kwargs)
        finally:
            with self.counts.get_lock():
                self.counts[0] -= width
                self.by_route[self.route] -= width
