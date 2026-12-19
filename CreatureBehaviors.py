import operator


class CreatureBehaviors:
    """Actions available to a creature's policy network."""

    ACTIONS = (
        "move_up",
        "move_down",
        "move_left",
        "move_right",
        "move_up_right",
        "move_up_left",
        "move_down_right",
        "move_down_left",
        "eat",
    )

    def _move(self, creature, network, dx, dy):
        world = creature.world
        next_x, next_y = creature.x + dx, creature.y + dy

        if not world.is_walkable(next_x, next_y):
            network.score -= 20
            return False

        creature.prev_x, creature.prev_y = creature.x, creature.y
        creature.update_position(next_x, next_y)
        world.update_position_dict(creature)
        return True

    def move_up(self, creature, network):
        return self._move(creature, network, 0, -1)

    def move_down(self, creature, network):
        return self._move(creature, network, 0, 1)

    def move_left(self, creature, network):
        return self._move(creature, network, -1, 0)

    def move_right(self, creature, network):
        return self._move(creature, network, 1, 0)

    def move_up_right(self, creature, network):
        return self._move(creature, network, 1, -1)

    def move_up_left(self, creature, network):
        return self._move(creature, network, -1, -1)

    def move_down_right(self, creature, network):
        return self._move(creature, network, 1, 1)

    def move_down_left(self, creature, network):
        return self._move(creature, network, -1, 1)

    def eat(self, creature, network):
        veg = creature.targeting.target_veg
        if veg is None or (creature.x, creature.y) != (veg.v_x, veg.v_y):
            network.score -= 40
            return False
        if (not veg.alive
                or (veg.claimed_by is not None and veg.claimed_by is not creature)):
            return False

        veg.claimed_by = creature
        veg.alive = False
        creature.world.remove_v_position_from_dict(veg)
        creature.vitals.hunger = min(
            creature.genome.max_hunger,
            creature.vitals.hunger + 40,
        )
        creature.logging.times_ate += 1
        return True

    def drink(self, creature, network):
        """Thirst is disabled in this simulation stage."""
        return False

    def perform_action(self, creature, network, action_index):
        """Dispatch a network-selected action; call after taking the output argmax."""
        try:
            action_index = operator.index(action_index)
        except TypeError:
            return False
        if not 0 <= action_index < len(self.ACTIONS):
            return False
        return getattr(self, self.ACTIONS[action_index])(creature, network)
