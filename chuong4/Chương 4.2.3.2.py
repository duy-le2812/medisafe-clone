# population_distribution_histogram.py

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Load data
cities = pd.read_csv('california_cities.csv')
population = cities['population_total']

# Create histogram using log10(population) for better visualization
plt.figure(figsize=(8, 6))
plt.hist(np.log10(population), bins=30, color='orange', edgecolor='black')
plt.xlabel('log₁₀(Population)')
plt.ylabel('Number of Cities')
plt.title('Distribution of City Populations in California (Log Scale)')
plt.grid(True, linestyle='--', alpha=0.7)
plt.tight_layout()
plt.show()
