from CreatureData import Genome, Logging, Targeting, Vitals
from  CreatureBehaviors import CreatureBehaviors
from network import NeuralNetwork
import numpy as np
class Creature:
    """A creature's position and basic survival vitals."""

    def __init__(self, x, y, world, interaction_manager=None, log=None,
                 logging=None, vitals=None, genome=None, targeting=None, behavior = None ,network = None ,**_unused):
        self.x, self.y = x, y
        self.world = world
        self.interaction_manager = interaction_manager
        self.log = log
        self.vitals = vitals if vitals is not None else Vitals()
        self.genome = genome if genome is not None else Genome()
        self.behavior = behavior if behavior is not None else CreatureBehaviors()
        self.network = network if network is not None else NeuralNetwork()
        self.targeting = targeting if targeting is not None else Targeting()
        self._last_veg_distance_position = None
        self._last_veg_distance_target = None
        self.logging = logging if logging is not None else Logging()
        if logging is None:
            self.logging.birth_time = world.sim_time - self.vitals.age
        self._last_vitals_update_time = world.sim_time
        self.px = self.py = 0
        self.alive = getattr(self.vitals, "alive", True)
    
        self._sync_pixel_position()

    def update_position(self, x, y):
        """Set the creature's grid position and keep its pixel position in sync."""
        self.x, self.y = x, y
        self._sync_pixel_position()
        self.update_target_veg_distance()

    def set_target_veg(self, veg):
        """Assign a vegetation target and initialize its distance tracking."""
        self.targeting.target_veg = veg
        self.update_target_veg_distance(reset_previous=True)

    def update_target_veg_distance(self, reset_previous=False):
        veg = self.targeting.target_veg
        if veg is None:
            self.targeting.prev_distance = None
            self.targeting.distance_veg = None
            self._last_veg_distance_position = None
            self._last_veg_distance_target = None
            return

        dx = veg.v_x - self.x
        dy = veg.v_y - self.y
        distance = (dx * dx + dy * dy) ** 0.5
        previous = self.targeting.distance_veg
        target_changed = veg is not self._last_veg_distance_target
        position = (self.x, self.y)
        moved = position != self._last_veg_distance_position
        if reset_previous or previous is None or target_changed:
            self.targeting.prev_distance = distance
        elif moved:
            self.targeting.prev_distance = previous
        self.targeting.distance_veg = distance
        self._last_veg_distance_position = position
        self._last_veg_distance_target = veg


    def update_perceived_tiles(self):
        """Refresh the visible tile coordinates without encoding their contents."""
        radius = max(0, int(self.genome.perceptive_radius))
        self.targeting.perceived_tiles = [
            (self.x + dx, self.y + dy)
            for dy in range(-radius, radius + 1)
            for dx in range(-radius, radius + 1)
        ]
        return self.targeting.perceived_tiles

    def _sync_pixel_position(self):
        tile_size = getattr(self.world, "tile_size", 1)
        self.px = self.x * tile_size + tile_size // 2
        self.py = self.y * tile_size + tile_size // 2

    def update_vitals(self):
        sim_time = self.world.sim_time
        elapsed = max(0, sim_time - self._last_vitals_update_time)
        self.vitals.hunger -= self.genome.hunger_rate * elapsed * 1.5
        self.vitals.age = max(0, sim_time - self.logging.birth_time)
        self._last_vitals_update_time = sim_time

    def check_alive(self):
        self.vitals.age = max(0, self.world.sim_time - self.logging.birth_time)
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
        self.update_position(self.x,self.y)
        self.update_perceived_tiles()
        self._sync_pixel_position()
        self.update_target_veg_distance()
        if not self.check_alive():
            return False
        self.update_vitals()
        return self.check_alive()

    def perform_action(self,index):
        return self.behavior.perform_action(self, self.network, index)

    def decide(self,input):
        return np.argmax(self.network.feedforward(input))

