from matplotlib import pyplot as plt
import numpy as np

x=np.arange(-10 , 10, 0.001)
y=x**3

plt.figure(figsize=(5,3))
plt.plot(x,y,'b')
plt.title('function plot y=x^3')
plt.xlabel('horizontal axis')
plt.ylabel('vertical axis')

plt.subplots_adjust(bottom=0.171)
plt.subplots_adjust(left=0.154)
plt.show()