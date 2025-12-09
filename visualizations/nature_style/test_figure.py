import numpy as np
import matplotlib.pyplot as plt

from nature_theme import set_nature_theme, COLOR_PALETTE, save_nature_figure

set_nature_theme()

x = np.linspace(0, 10, 50)
y = np.sin(x)

fig, ax = plt.subplots(figsize=(3.5, 3.5))  # ~single column
ax.plot(x, y, color=COLOR_PALETTE["blue"])
ax.set_xlabel("Time (a.u.)")
ax.set_ylabel("Signal (a.u.)")
ax.set_title("Test Nature-style Plot")

save_nature_figure(fig, "scatter_example")
