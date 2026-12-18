class Item:
    """Manager entre estado dropped y using."""

    def __init__(self, name, using_factory, dropped_factory=None):
        self.name = name
        self.using_factory = using_factory
        self.dropped_factory = dropped_factory

    def create_using(self, owner):
        return self.using_factory(owner)

    def create_dropped(self, x, y):
        if self.dropped_factory is None:
            raise Exception("Este item no tiene forma dropped")
        return self.dropped_factory(x, y)
