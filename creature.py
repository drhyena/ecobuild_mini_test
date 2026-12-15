from CreatureData import Genome, Logging, Vitals


class Creature:
    """A creature's position and basic survival vitals."""

    def __init__(self, x, y, world, interaction_manager=None, log=None,
                 logging=None, vitals=None, genome=None, **_unused):
        self.x, self.y = x, y
        self.world = world
        self.interaction_manager = interaction_manager
        self.log = log
        self.vitals = vitals if vitals is not None else Vitals()
        self.genome = genome if genome is not None else Genome()
        self.logging = logging if logging is not None else Logging()
        self.logging.birth_time = getattr(self.logging, "birth_time", world.sim_time)
        self.px = self.py = 0
        self.alive = getattr(self.vitals, "alive", True)
        
        self._sync_pixel_position()

    def update_position(self, x, y):
        """Set the creature's grid position and keep its pixel position in sync."""
        self.x, self.y = x, y
        self._sync_pixel_position()

    def _sync_pixel_position(self):
        tile_size = getattr(self.world, "tile_size", 1)
        self.px = self.x * tile_size + tile_size // 2
        self.py = self.y * tile_size + tile_size // 2

    def update_vitals(self):
        dt = self.world.dt
        self.vitals.hunger -= self.genome.hunger_rate * dt * 1.5
        self.vitals.age = self.world.sim_time - self.logging.birth_time

    def check_alive(self):
        if not self.alive or not getattr(self.vitals, "alive", True):
            self.alive = False
            return False

        cause = None
        if self.vitals.age >= 100:
            cause = "age"
        elif self.vitals.hunger <= 0:
            cause = "hunger"
        if cause is None:
            return True

        self.alive = False
        self.vitals.alive = False
        self.logging.cause_of_death = cause
        self.logging.death_time = self.world.sim_time
        if self.interaction_manager is not None:
            self.interaction_manager.kill_creature(self)
        return False

    def update(self):
        """Advance position bookkeeping and survival vitals for one world step."""
        self._sync_pixel_position()
        if not self.check_alive():
            return False
        self.update_vitals()
        return self.check_alive()
