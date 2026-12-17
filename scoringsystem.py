class ScoringSystem:
    def __init__(self):
        self.last_second = 0
        self.last_eaten_counts = {}

    def time_check(self, sim_time,network):
        """Return True once when simulation time crosses a whole second."""
        current_second = int(sim_time)

        if current_second < self.last_second:
            self.last_second = 0

        if current_second > self.last_second:
            self.last_second = current_second
            network.score+=20
            return True

        return False

    def check_distance_reduced(self, creature,network):
        """Return (closer, tiles_reduced) from the creature's last distance update."""
        previous = creature.targeting.prev_distance
        current = creature.targeting.distance_veg
        if previous is None or current is None:
            return False, 0.0

        tiles_reduced = previous - current
        if tiles_reduced > 0:
            network.score +=20
        else:
            network.score -=20

    def check_veg_eaten(self, creature,network):
        """Return (ate_since_last_check, total_eaten) for this creature."""
        total_eaten = creature.logging.times_ate
        previous_total = self.last_eaten_counts.get(creature, 0)
        self.last_eaten_counts[creature] = total_eaten
        if  total_eaten > previous_total:
            network.score+=100
        else:
            network.score-=20
