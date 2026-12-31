import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)

N = 10
x = np.linspace(0, 1, N)
t = np.sin(2*np.pi*x) + np.random.normal(0, 0.3, N)

def fit(x, t, M):
    Phi = np.vander(x, M + 1, increasing=True)
    w = np.linalg.lstsq(Phi, t, rcond=None)[0]
    return w

def predict(x, w):
    Phi = np.vander(x, len(w), increasing=True)
    return Phi@w

x_plot = np.linspace(0, 1, 100)
order_list = [1, 2, 3, 4, 5, 6, 7, 8, 9]
fig, axes = plt.subplots(1, len(order_list), figsize=(len(order_list)*4, 4))
for ax, M in zip(axes, order_list):
    w = fit(x, t, M)
    ax.scatter(x, t, facecolors="none", edgecolors="b")
    ax.plot(x_plot, np.sin(2*np.pi*x_plot), "g")
    ax.plot(x_plot, predict(x_plot, w), "r")
    ax.set_title(f"M = {M}")
    ax.set_ylim(-1.5, 1.5)

plt.show()
