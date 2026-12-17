#have 12 networks with each of their scores.
#pick best 4. 
#extract weights
#pick 5% of weights at random.
#change those 5% randomly
#create 12 new mutated network simulations
import random 


no_percent = 1
mutation_extent = .5

class GeneticSequencer:
    def __init__(self):
        pass



    def mutate_weights(self,networklist):
        for x in networklist:
            for y in x.layers:
                random_end = 5/100 * 442
                for r in range(random_end+1):
                    random_index_weight = random.randint(0, 441)  # inclusive
                    random_index_neuron = random.randint(0,5)
                    weight = y[random_index, j]



    def find_no_of_mutations(self,network):
        total_weights = 0
       
        for layer in network.layers:
            total_weights += layer.shape[0] * layer.shape[1]

        max_mutations_weights = no_percent/100 * total_weights

        total_biases = total_biases = sum(bias.size for bias in network.biases)
        max_mutations_biases = no_percent/100 * total_biases

        return max_mutations_weights,max_mutations_biases

    def mutate(self,network):

        max_weights,max_biases = self.find_no_of_mutations(network)

        for x in range(max_weights):
            for layer in network.layers:
                shape = layer.shape

                rn = random.randint(0,shape[1])
                rw = random.randint(0,shape[0])

                layer[rw][rn] = self.commit_mutation(layer[rw][rn])

                



    def commit_mutation(number):
        m = random.randint(0,1)
        if m ==0:
            return number - (number*mutation_extent)
        else:
            return number + (number*mutation_extent)