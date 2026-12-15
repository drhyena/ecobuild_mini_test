# -----------------------------
# Screen
# -----------------------------
WIDTH, HEIGHT = 700, 700
TILE_SIZE = 8
GRID_WIDTH = WIDTH // TILE_SIZE
GRID_HEIGHT = HEIGHT // TILE_SIZE

# -----------------------------
# Simulation layout and setup
# -----------------------------
SIM_COUNT = 12
PANEL_COLUMNS = 4
PANEL_ROWS = (SIM_COUNT + PANEL_COLUMNS - 1) // PANEL_COLUMNS
PANEL_WIDTH = 300
PANEL_HEIGHT = 300
VIEW_MARGIN_TILES = 3
CREATURE_PERCEPTION_RADIUS = 10
SIM_FPS = 60
MAX_FRAME_DT = 0.1

# -----------------------------
# Vegetation
# -----------------------------
MAX_VEG_COUNT = 200
VEG_PER_SIM = 250

# -----------------------------
# Noise parameters for world generation
# -----------------------------
NOISE_SCALE = 190
NOISE_OCTAVES = 4      # Not used now (OpenSimplex basic)
NOISE_PERSISTENCE = 0.45
NOISE_LACUNARITY = 2.0

WORLD_SEED = None        # None for random
NUM_LAKES = 5
LAKE_RADIUS = (5, 9)
LAKE_FEATURE_SIZE = 12
LAKE_WOBBLE = 0.35
MIN_WATER_BODY = 30
MIN_LAND_PIECE = 60
NUM_RIVERS = 2
RIVER_WIDTH = 3
RIVER_MEANDER = 0.25
RIVER_FEATURE_SIZE = 15
ENSURE_CONNECTED_LAND = True
