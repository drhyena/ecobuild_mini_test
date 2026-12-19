#have 12 networks with each of their scores.
#pick best 4. 
#extract weights
#pick 5% of weights at random.
#change those 5% randomly
#create 12 new mutated network simulations
import random 
import copy


NO_PERCENT = 1
MUTATION_EXTENT = .5
ZERO_VALUE_MUTATION = .05

class GeneticSequencer:
    def __init__(self):
        pass

    def select_top_four(self,networklist):
        return sorted(networklist, key=lambda network: network.score, reverse=True)[:4]
    

    def mutate_weights(self,networklist):
        top_four = self.select_top_four(networklist)
        for network in top_four:
            self.mutate(network)

    def create_next_generation(self, networklist, population_size):
        """Create mutated offspring from the highest-scoring networks."""
        parents = self.select_top_four(networklist)
        if not parents:
            raise ValueError("Cannot create a generation without parent networks.")

        offspring = []
        for child_index in range(population_size):
            child = copy.deepcopy(parents[child_index % len(parents)])
            child.score = 0
            self.mutate(child)
            offspring.append(child)
        return offspring



    def find_no_of_mutations(self,network):
        total_weights = 0
       
        for layer in network.layers:
            total_weights += layer.shape[0] * layer.shape[1]

        max_mutations_weights = round(NO_PERCENT / 100 * total_weights)

        total_biases = sum(bias.size for bias in network.biases)
        max_mutations_biases = round(NO_PERCENT / 100 * total_biases)

        return max_mutations_weights,max_mutations_biases

    def mutate(self,network):

        max_weights,max_biases = self.find_no_of_mutations(network)
        chosen_weights = set()
        chosen_biases = set()

        x = 0
        while x < max_weights:
            rw, rn, layer_index, layer = self.pick_mutation(network)
            slot = (layer_index, rw, rn)
            if slot not in chosen_weights:
                layer[rw, rn] = self.commit_mutation(layer[rw, rn])
                chosen_weights.add(slot)
                x += 1

        y = 0
        while y < max_biases:
            rb, bias_layer_index, bias_layer = self.pick_mutationb(network)
            slot = (bias_layer_index, rb)
            if slot not in chosen_biases:
                bias_layer[rb] = self.commit_mutation(bias_layer[rb])
                chosen_biases.add(slot)
                y += 1

    def pick_mutation(self,network):
        layer_index = random.randrange(len(network.layers))
        layer = network.layers[layer_index]
        shape = layer.shape
        rn = random.randrange(shape[1])
        rw = random.randrange(shape[0])
        return rw, rn, layer_index, layer

    def pick_mutationb(self,network):
        bias_layer_index = random.randrange(len(network.biases))
        bias_layer = network.biases[bias_layer_index]
        rb = random.randrange(bias_layer.shape[0])
        return rb, bias_layer_index, bias_layer

                



    def commit_mutation(self,number):
        if number == 0:
            return random.uniform(-ZERO_VALUE_MUTATION, ZERO_VALUE_MUTATION)
        m = random.randint(0,1)
        if m ==0:
            return number - (number*MUTATION_EXTENT)
        else:
            return number + (number*MUTATION_EXTENT)
