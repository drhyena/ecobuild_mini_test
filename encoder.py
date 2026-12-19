#encoder is responsible for converting the sim's data into proper input for the network.  

#1 - land, 0 - water, 8 - veg, 5 - opposite species, 2 - self 

import numpy  as np

class Encoder:
    def __init__(self):
        self.encodings = {"land": 1, "water" :0,"prey": 5, "predator": 7}
        


    def get_inputs(self, creature):
        input_cords = []

        for x, y in creature.targeting.perceived_tiles:
            if not (0 <= x < creature.world.grid_width and 0 <= y < creature.world.grid_height):
                input_cords.append(0)
                continue
            if creature.world.map_grid[x][y] == "water":
                input_cords.append(0)
            elif creature.world.v_position_dict.get((x, y)):
                input_cords.append(8)
            else:
                input_cords.append(1)


        if len(input_cords) != 441:
            raise ValueError(f"Expected 441 tile inputs, got {len(input_cords)}")
        
        input_cords.append(creature.vitals.hunger)
        input_cords.append(0) #placeholder for thirst
    

        return np.array(input_cords, dtype=float).reshape(1, 443)

