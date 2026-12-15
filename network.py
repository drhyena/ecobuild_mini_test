import numpy as np

class NeuralNetwork:
    def __init__(self):
        self.layers = []      # weight matrices only: layers[0] = w1 (30x5), layers[1] = w2 (5x3)

    def create_layer(self, no_of_neurons, no_of_weights):
        # column = one neuron, rows = its incoming weights
        w = np.random.randn(no_of_weights, no_of_neurons) * np.sqrt(1 / no_of_weights)
        self.layers.append(w)

    def sigmoid(self, x):
        return 1 / (1 + np.exp(-x))

    def sigmoid_derivative(self, a):          # a is already a sigmoid output
        return a * (1 - a)

    def loss(self, out, Y):
        return 0.5 * np.sum((out - Y) ** 2)

    def feedforward(self, x):
        a = self.sigmoid(x.dot(self.layers[0]))
        for d in self.layers[1:]:
            a = self.sigmoid(a.dot(d))
        return a

                      # (3, 30)
network = NeuralNetwork()

# 400 neurons, 443 weights
# 256 neurons, 400 weights 
# 100 neurons, 256 weights
network.create_layer(400, 442)    # 5 neurons, 30 weights each -> w1 (30x5)
network.create_layer(256, 400)     # 3 neurons, 5 weights each  -> w2 (5x3)
network.create_layer(100,256)
network.create_layer(9,100)


# 8 directions. eat()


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

