import random
import sys

sys.dont_write_bytecode = True

import pygame

from config import (
    GRID_WIDTH, GRID_HEIGHT, TILE_SIZE, NOISE_SCALE, WORLD_SEED,
    SIM_COUNT, PANEL_COLUMNS, PANEL_ROWS, PANEL_WIDTH, PANEL_HEIGHT,
    VEG_PER_SIM, VIEW_MARGIN_TILES, CREATURE_PERCEPTION_RADIUS,
    SIM_FPS, MAX_FRAME_DT, NUM_LAKES, LAKE_RADIUS, LAKE_FEATURE_SIZE,
    LAKE_WOBBLE, MIN_WATER_BODY, MIN_LAND_PIECE, NUM_RIVERS,
    RIVER_WIDTH, RIVER_MEANDER, RIVER_FEATURE_SIZE, ENSURE_CONNECTED_LAND,
)
from CreatureData import Genome
from creature import Creature
from renderer import Renderer
from veg import Veg
from world import World


def create_simulation(index, generation=0):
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
        genome=Genome(perceptive_radius=CREATURE_PERCEPTION_RADIUS),
    )
    world.creature_list = {creature}
    world.set_position_dict()

    world.veg_list = [Veg(*random.choice(world.land_tiles)) for _ in range(VEG_PER_SIM)]
    world.set_v_position_dict()
    return world, creature


def main():
    pygame.init()
    screen_width = PANEL_COLUMNS * PANEL_WIDTH
    screen_height = PANEL_ROWS * PANEL_HEIGHT
    renderer = Renderer(screen_width, screen_height, TILE_SIZE)
    clock = pygame.time.Clock()
    simulations = [create_simulation(i) for i in range(SIM_COUNT)]
    generations = [0] * SIM_COUNT

    running = True
    while running:
        dt = min(clock.tick(SIM_FPS) / 1000, MAX_FRAME_DT)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        renderer.screen.fill((0, 0, 0))
        for index in range(SIM_COUNT):
            world, creature = simulations[index]
            world.dt = dt
            world.sim_time += dt
            creature.update()

            if not creature.vitals.alive:
                renderer.invalidate_world(world)
                generations[index] += 1
                world, creature = create_simulation(index, generations[index])
                simulations[index] = (world, creature)

            row, column = divmod(index, PANEL_COLUMNS)
            viewport = pygame.Rect(
                column * PANEL_WIDTH,
                row * PANEL_HEIGHT,
                PANEL_WIDTH,
                PANEL_HEIGHT,
            )
            renderer.draw_world(world, creature, viewport, margin=VIEW_MARGIN_TILES)
            minutes = int(world.sim_time // 60)
            seconds = int(world.sim_time % 60)
            renderer.draw_panel_label(
                f"Sim {index + 1} {minutes:02d}:{seconds:02d}"
                f" H{max(0, creature.vitals.hunger):.0f}",
                viewport,
            )

        renderer.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
