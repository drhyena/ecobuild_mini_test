import pygame


class Renderer:
    def __init__(self, width, height, tile_size):
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("EcoBuild — 10 simulation views")
        self.tile_size = tile_size
        self._world_surfaces = {}
        self.font = pygame.font.Font(None, 18)

    def _build_world_surface(self, world):
        surface = pygame.Surface(
            (world.grid_width * self.tile_size, world.grid_height * self.tile_size)
        )
        shore = set(world.shore_tiles)
        for x in range(world.grid_width):
            for y in range(world.grid_height):
                if (x, y) in shore:
                    color = (194, 178, 128)
                elif world.map_grid[x][y] == "water":
                    color = (30, 90, 160)
                else:
                    color = (40, 160, 60)
                pygame.draw.rect(
                    surface, color,
                    (x * self.tile_size, y * self.tile_size,
                     self.tile_size, self.tile_size),
                )
        return surface.convert()

    def invalidate_world(self, world=None):
        """Clear the terrain cache for one world, or for all worlds."""
        if world is None:
            self._world_surfaces.clear()
        else:
            self._world_surfaces.pop(id(world), None)

    def draw_world(self, world, creature, viewport, margin=3):
        """Draw the creature's perceived square plus a margin, centered in viewport."""
        surface = self._world_surfaces.get(id(world))
        if surface is None:
            surface = self._build_world_surface(world)
            self._world_surfaces[id(world)] = surface

        radius = max(0, int(creature.genome.perceptive_radius)) + margin
        view_tiles = radius * 2 + 1
        view_pixels = view_tiles * self.tile_size
        # Clamp the camera to the world so its square view stays full-sized
        # near map edges. The creature moves off-center when the camera clamps.
        camera_x = max(0, min(creature.x - radius, world.grid_width - view_tiles))
        camera_y = max(0, min(creature.y - radius, world.grid_height - view_tiles))
        source_width = min(view_tiles, world.grid_width - camera_x)
        source_height = min(view_tiles, world.grid_height - camera_y)
        source = pygame.Rect(
            camera_x * self.tile_size,
            camera_y * self.tile_size,
            source_width * self.tile_size,
            source_height * self.tile_size,
        )

        self.screen.set_clip(viewport)
        self.screen.fill((0, 0, 0), viewport)
        dest = (viewport.centerx - view_pixels // 2, viewport.centery - view_pixels // 2)
        self.screen.blit(surface, dest, source)

        # Keep creatures and vegetation aligned with the same camera as terrain.
        for other in world.creature_list:
            if not other.vitals.alive:
                continue
            if (not camera_x <= other.x < camera_x + view_tiles
                    or not camera_y <= other.y < camera_y + view_tiles):
                continue
            sx = dest[0] + (other.x - camera_x) * self.tile_size + self.tile_size // 2
            sy = dest[1] + (other.y - camera_y) * self.tile_size + self.tile_size // 2
            if viewport.collidepoint(sx, sy):
                color = (255, 255, 255) if other.genome.type == "predator" else (0, 255, 0)
                pygame.draw.circle(self.screen, color, (sx, sy), max(2, self.tile_size // 2))

        for veg in world.veg_list:
            if not veg.alive:
                continue
            if (not camera_x <= veg.v_x < camera_x + view_tiles
                    or not camera_y <= veg.v_y < camera_y + view_tiles):
                continue
            sx = dest[0] + (veg.v_x - camera_x) * self.tile_size + self.tile_size // 2
            sy = dest[1] + (veg.v_y - camera_y) * self.tile_size + self.tile_size // 2
            if viewport.collidepoint(sx, sy):
                pygame.draw.circle(self.screen, (255, 0, 0), (sx, sy), max(2, self.tile_size // 2))

        self.screen.set_clip(None)

    def draw_panel_label(self, text, viewport):
        label = self.font.render(text, True, (255, 255, 255))
        self.screen.blit(label, (viewport.x + 8, viewport.y + 6))
        pygame.draw.rect(self.screen, (210, 210, 210), viewport, 1)

    def flip(self):
        pygame.display.flip()
