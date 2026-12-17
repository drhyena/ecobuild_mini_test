class ScoringSystem:
    def __init__(self, world=None):
        self.last_second = 0
        self.last_eaten_counts = {}
        self.world = world

    def time_check(self, sim_time, network=None):
        """Return True once per elapsed simulation second and award survival points."""
        current_second = int(sim_time)
        if current_second < self.last_second:
            self.last_second = 0

        if current_second > self.last_second:
            self.last_second = current_second
            if network is not None:
                network.score += 10
            return True
        return False

    def check_distance_reduced(self, creature, network=None):
        """Return whether the target got closer and by how many tiles."""
        previous = creature.targeting.prev_distance
        current = creature.targeting.distance_veg
        if previous is None or current is None:
            return False, 0.0

        tiles_reduced = previous - current
        if tiles_reduced > 0:
            if network is not None:
                network.score += 20
            return True, tiles_reduced
        return False, 0.0

    def check_veg_eaten(self, creature, network=None):
        """Return whether food was eaten since the last check and the lifetime total."""
        total_eaten = creature.logging.times_ate
        previous_total = self.last_eaten_counts.get(creature, 0)
        self.last_eaten_counts[creature] = total_eaten
        if total_eaten > previous_total and network is not None:
            network.score += 200 * (total_eaten - previous_total)
        return total_eaten > previous_total, total_eaten

    @staticmethod
    def reduce_score(network, score):
        network.score -= score

    @staticmethod
    def increase_score(network, score):
        network.score += score

    def check_if_not_walkable(self, x, y, network):
        if self.world is not None and not self.world.is_walkable(x, y):
            network.score -= 20
