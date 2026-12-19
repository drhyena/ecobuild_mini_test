import numpy as np

class NeuralNetwork:
    def __init__(self):
        self.layers = []      # rows are incoming weights; columns are neurons
        self.biases = []      # one bias per neuron in each layer
        self.score = 0
        self.create_game_network()
        
    def create_layer(self, no_of_neurons, no_of_weights):
        # Each column contains the incoming weights for one neuron.
        w = np.random.randn(no_of_weights, no_of_neurons) * np.sqrt(1 / no_of_weights)
        self.layers.append(w)
        self.biases.append(np.zeros(no_of_neurons))

    def relu(self, x):
        return np.maximum(0, x)

    def relu_derivative(self, a):             # a is already a ReLU output
        return (a > 0).astype(float)

    def loss(self, out, Y):
        return 0.5 * np.sum((out - Y) ** 2)

    def feedforward(self, x):
        a = np.asarray(x, dtype=float)
        for index, (weights, bias) in enumerate(zip(self.layers, self.biases)):
            z = a.dot(weights) + bias
            a = self.relu(z) if index < len(self.layers) - 1 else z
        return a


    def create_game_network(self):
        self.layers.clear()
        self.biases.clear()
        self.create_layer(128, 443)
        self.create_layer(64, 128)
        self.create_layer(9, 64)       # One linear output per available action.



                
network = NeuralNetwork()
network.create_game_network()

for layer_index, (weights, bias) in enumerate(zip(network.layers, network.biases), start=1):
    print(
        f"Layer {layer_index}: {weights.shape[0]} incoming weights per neuron, "
        f"{weights.shape[1]} neurons, {bias.size} biases"
    )





