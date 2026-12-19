import random
import sys

sys.dont_write_bytecode = True

import pygame

from config import (
    GRID_WIDTH, GRID_HEIGHT, TILE_SIZE, NOISE_SCALE, WORLD_SEED,
    SIM_COUNT, PANEL_COLUMNS, PANEL_ROWS, PANEL_WIDTH, PANEL_HEIGHT,
    VIEW_MARGIN_TILES, CREATURE_PERCEPTION_RADIUS,
    INITIAL_VEG_MIN_DISTANCE, VEG_RESPAWN_DISTANCE_STEP,
    SIM_FPS, MAX_FRAME_DT, SIM_STEPS_PER_FRAME, NUM_LAKES, LAKE_RADIUS, LAKE_FEATURE_SIZE,
    LAKE_WOBBLE, MIN_WATER_BODY, MIN_LAND_PIECE, NUM_RIVERS,
    RIVER_WIDTH, RIVER_MEANDER, RIVER_FEATURE_SIZE, ENSURE_CONNECTED_LAND,
)
from CreatureData import Genome
from creature import Creature
from renderer import Renderer
from veg import Veg
from world import World
from encoder import Encoder
from geneticselection import GeneticSequencer
from scoringsystem import ScoringSystem


encode = Encoder()

def spawn_target_veg(world, creature, previous_veg=None):
    """Place one target plant on visible land, farther away after each meal."""
    radius = max(0, int(creature.genome.perceptive_radius))
    min_distance = INITIAL_VEG_MIN_DISTANCE
    previous_position = None
    if previous_veg is not None:
        previous_position = (previous_veg.v_x, previous_veg.v_y)
        previous_distance = max(
            abs(previous_position[0] - creature.x),
            abs(previous_position[1] - creature.y),
        )
        min_distance = min(radius, previous_distance + VEG_RESPAWN_DISTANCE_STEP)

    visible_land = [
        tile for tile in world.land_tiles
        if max(abs(tile[0] - creature.x), abs(tile[1] - creature.y)) <= radius
        and tile != (creature.x, creature.y)
        and tile != previous_position
    ]
    farther_tiles = [
        tile for tile in visible_land
        if max(abs(tile[0] - creature.x), abs(tile[1] - creature.y)) >= min_distance
    ]
    candidates = farther_tiles or visible_land
    if not candidates:
        candidates = [(creature.x, creature.y)]

    veg = Veg(*random.choice(candidates))
    world.veg_list = [veg]
    world.set_v_position_dict()
    creature.set_target_veg(veg)
    return veg


def create_simulation(index, generation=0, network=None):
    seed = None if WORLD_SEED is None else WORLD_SEED + index + generation * SIM_COUNT
    world = World(
        GRID_WIDTH, GRID_HEIGHT, TILE_SIZE, NOISE_SCALE, seed,
        num_lakes=NUM_LAKES,
        lake_radius=LAKE_RADIUS,
        lake_feature_size=LAKE_FEATURE_SIZE,
        lake_wobble=LAKE_WOBBLE,
        min_water_body=MIN_WATER_BODY,
        min_land_piece=MIN_LAND_PIECE,
        num_rivers=NUM_RIVERS,
        river_width=RIVER_WIDTH,
        river_meander=RIVER_MEANDER,
        river_feature_size=RIVER_FEATURE_SIZE,
        ensure_connected=ENSURE_CONNECTED_LAND,
    )

    creature_position = random.choice(world.land_tiles)
    creature = Creature(
        *creature_position,
        world,
        genome=Genome(
            perceptive_radius=CREATURE_PERCEPTION_RADIUS,
            generation=generation,
        ),
        network=network,
    )
    creature.scoring = ScoringSystem()
    world.creature_list = {creature}
    world.set_position_dict()

    spawn_target_veg(world, creature)
    return world, creature


def stop_simulation(renderer, simulations, index):
    """Remove a stopped simulation from the active list and release its references."""
    simulation = simulations[index]
    if simulation is None:
        return

    world, creature = simulation
    renderer.invalidate_world(world)
    world.creature_list.clear()
    world.veg_list.clear()
    world.position_dict.clear()
    world.v_position_dict.clear()
    creature.set_target_veg(None)
    creature.world = None
    simulations[index] = None


def step_simulation(world, creature, dt):
    """Advance one creature by one simulation tick."""
    if not creature.vitals.alive:
        return

    world.dt = dt
    world.sim_time += dt
    creature.update()
    if creature.vitals.alive:
        creature.update_perceived_tiles()
        network_input = encode.get_inputs(creature)
        decision = creature.decide(network_input)
        previous_position = (creature.x, creature.y)
        previous_meals = creature.logging.times_ate
        creature.scoring.time_check(world.sim_time, creature.network)
        creature.perform_action(decision)

        if (creature.x, creature.y) != previous_position:
            creature.scoring.check_distance_reduced(creature, creature.network)
        if creature.logging.times_ate > previous_meals:
            creature.scoring.check_veg_eaten(creature, creature.network)

    if (creature.vitals.alive
            and creature.targeting.target_veg is not None
            and not creature.targeting.target_veg.alive):
        spawn_target_veg(
            world, creature, previous_veg=creature.targeting.target_veg
        )


def main():
    pygame.init()
    screen_width = PANEL_COLUMNS * PANEL_WIDTH
    screen_height = PANEL_ROWS * PANEL_HEIGHT
    renderer = Renderer(screen_width, screen_height, TILE_SIZE)
    clock = pygame.time.Clock()
    genetic_sequencer = GeneticSequencer()
    generation = 0
    simulations = [create_simulation(i, generation) for i in range(SIM_COUNT)]

    running = True
    while running:
        dt = min(clock.tick(SIM_FPS) / 1000, MAX_FRAME_DT)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        renderer.screen.fill((0, 0, 0))
        for index in range(SIM_COUNT):
            world, creature = simulations[index]
            for _ in range(SIM_STEPS_PER_FRAME):
                step_simulation(world, creature, dt)

            row, column = divmod(index, PANEL_COLUMNS)
            viewport = pygame.Rect(
                column * PANEL_WIDTH,
                row * PANEL_HEIGHT,
                PANEL_WIDTH,
                PANEL_HEIGHT,
            )
            # Draw this creature's camera view and status in its simulation panel.
            renderer.draw_world(world, creature, viewport, margin=VIEW_MARGIN_TILES)
            minutes = int(creature.vitals.age // 60)
            seconds = int(creature.vitals.age % 60)
            renderer.draw_panel_label(
                f"Sim {index + 1} G{creature.genome.generation} {minutes:02d}:{seconds:02d}"
                f" {'alive' if creature.vitals.alive else 'dead'}"
                f" H{max(0, creature.vitals.hunger):.0f}",
                viewport,
            )

        renderer.flip()

        if running and all(not creature.vitals.alive for _, creature in simulations):
            # Select and mutate the best networks before disposing of this batch.
            parent_networks = [creature.network for _, creature in simulations]
            next_networks = genetic_sequencer.create_next_generation(
                parent_networks, SIM_COUNT
            )
            # Dispose the completed generation before creating its replacement batch.
            for index in range(SIM_COUNT):
                stop_simulation(renderer, simulations, index)
            generation += 1
            simulations = [
                create_simulation(i, generation, next_networks[i])
                for i in range(SIM_COUNT)
            ]

    for index in range(SIM_COUNT):
        stop_simulation(renderer, simulations, index)
    pygame.quit()


if __name__ == "__main__":
    main()
