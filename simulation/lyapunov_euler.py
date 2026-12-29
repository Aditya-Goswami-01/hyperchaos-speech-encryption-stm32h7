import numpy as np
import matplotlib.pyplot as plt

# =============================
# PARAMETERS
# =============================
a, b, c = 10, 8/3, 28
d, k, h, l = 1.12, 7.3, -1, -1

dt = 0.001
T = 100
N = int(T/dt)

# =============================
# INITIAL CONDITIONS
# =============================
X0 = np.array([0.11, 0.27, 0.33, 0.19, 0.23, 0.29])

# =============================
# SYSTEM FUNCTION
# =============================
def system(X):
    x, y, z, u, v, w = X

    dx = np.zeros(6)
    dx[0] = a*(y-x) + u + np.sin(v)
    dx[1] = c*x - y - x*z + v + np.cos(w)
    dx[2] = -b*z + x*y + np.tanh(x)
    dx[3] = d*u - x*z + y*z
    dx[4] = -k*y + x*w + np.sin(z)
    dx[5] = h*w + l*y + np.cos(x*y)

    return dx

# =============================
# EULER METHOD
# =============================
def euler(X):
    return X + dt * system(X)

# =============================
# JACOBIAN
# =============================
def jacobian(X):
    x, y, z, u, v, w = X

    J = np.zeros((6,6))

    J[0,0] = -a
    J[0,1] = a
    J[0,3] = 1
    J[0,4] = np.cos(v)

    J[1,0] = c - z
    J[1,1] = -1
    J[1,2] = -x
    J[1,4] = 1
    J[1,5] = -np.sin(w)

    J[2,0] = y + (1 - np.tanh(x)**2)
    J[2,1] = x
    J[2,2] = -b

    J[3,0] = -z
    J[3,1] = z
    J[3,2] = -x + y
    J[3,3] = d

    J[4,0] = w
    J[4,1] = -k
    J[4,2] = np.cos(z)
    J[4,5] = x

    J[5,0] = -np.sin(x*y)*y
    J[5,1] = l - np.sin(x*y)*x
    J[5,5] = h

    return J

# =============================
# EULER FOR VARIATIONAL MATRIX
# =============================
def euler_Q(Q, X):
    J = jacobian(X)
    return Q + dt * (J @ Q)

# =============================
# TRAJECTORY SIMULATION (EULER)
# =============================
X = X0.copy()
traj = np.zeros((6, N))

for i in range(N):
    traj[:, i] = X
    X = euler(X)

# Remove transient
traj = traj[:, 5000:]

x, y, z, u, v, w = traj

# =============================
# PLOTTING (SAME AS RK4)
# =============================
fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.plot(x, y, z, linewidth=0.4)
ax.set_title("Euler Method: 6D Hyperchaotic System (x-y-z)")

plt.figure()
plt.plot(x, y)
plt.title("Euler: x-y Projection")

plt.figure()
plt.plot(y, z)
plt.title("Euler: y-z Projection")

plt.figure()
plt.plot(u, v)
plt.title("Euler: u-v Projection")

plt.figure()
plt.plot(v, w)
plt.title("Euler: v-w Projection")

# =============================
# LYAPUNOV EXPONENTS (EULER)
# =============================
X = X0.copy()
dim = 6

Q = np.eye(dim)
LE = np.zeros(dim)

# Remove transient
for i in range(100000):
    X = euler(X)

# LE computation
for i in range(N):
    X = euler(X)
    Q = euler_Q(Q, X)

    # QR decomposition
    Q, R = np.linalg.qr(Q)

    LE += np.log(np.abs(np.diag(R)))

# Normalize
LE = LE / (N * dt)

print("\nLyapunov Exponents (Euler Method):")
print(LE)

plt.show()
