import numpy as np

class NeuralNetwork:
    def __init__(self):
        self.layers = []      # rows are incoming weights; columns are neurons
        self.biases = []      # one bias per neuron in each layer
        self.score = 0
        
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
        self.create_layer(128, 442)
        self.create_layer(64, 128)
        self.create_layer(9, 64)       # Linear outputs are action scores.



                
network = NeuralNetwork()
network.create_game_network()

for layer_index, (weights, bias) in enumerate(zip(network.layers, network.biases), start=1):
    print(
        f"Layer {layer_index}: {weights.shape[0]} incoming weights per neuron, "
        f"{weights.shape[1]} neurons, {bias.size} biases"
    )





# 8 directions. eat()
X = np.ones((1, 442), dtype=float)  # all land
X[0, 220] = -7                     # creature at the center: (10, 10)
X[0, 8 * 21 + 13] = 8             # vegetation at (13, 8)
X[0, 441] = 0.75                   # normalized hunger

print(network.feedforward(X))      # output shape: (1, 9)

print(np.round(network.feedforward(X), 2))    # rows should approach the identity matrix

import matplotlib.pyplot as plt

# plotting accuracy
#plt.plot(acc)
#plt.ylabel('Accuracy')
#plt.xlabel("Epochs:")
#plt.show()

# plotting Loss
#plt.plot(losses)
#plt.ylabel('Loss')
#plt.xlabel("Epochs:")
#plt.show()

def predict(x):
    x = np.array(x).reshape(1, 30)
    out = network.feedforward(x)              # (1, 3)
    k = np.argmax(out)                        # index of the largest output
    print(f"Image is of letter {'ABC'[k]}.  (scores: {np.round(out[0], 3)})")
    plt.imshow(x.reshape(5, 6), cmap="gray_r")
    plt.show()

