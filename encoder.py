#encoder is responsible for converting the sim's data into proper input for the network.  



class Encoder:
    def __init__(self,world):
        self.encodings = {"land": 1, "water" :0,"prey": 5, "predator": 7}
        self.world = world



    def get_cord_inputs(self,creature):
        input_cords = set()
        for x in creature.perspective_tiles:
            if self.world.map_grid[x[0]][x[1]] == "land":
                if self.world.v_position_dict[x[0]][x[1]]:
                    input_cords.add(8)
                else:
                    input_cords(1)
                
            elif self.world.map_grid[x[0]][x[1]] == "water":
                input_cords.add(0)


