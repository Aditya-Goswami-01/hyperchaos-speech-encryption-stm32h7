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
# RK4 FOR STATE
# =============================
def rk4(X):
    k1 = system(X)
    k2 = system(X + 0.5*dt*k1)
    k3 = system(X + 0.5*dt*k2)
    k4 = system(X + dt*k3)
    return X + (dt/6)*(k1 + 2*k2 + 2*k3 + k4)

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
# RK4 FOR VARIATIONAL MATRIX
# =============================
def rk4_Q(Q, X):
    J1 = jacobian(X)
    k1 = J1 @ Q

    X2 = X + 0.5*dt*system(X)
    J2 = jacobian(X2)
    k2 = J2 @ (Q + 0.5*dt*k1)

    X3 = X + 0.5*dt*system(X2)
    J3 = jacobian(X3)
    k3 = J3 @ (Q + 0.5*dt*k2)

    X4 = X + dt*system(X3)
    J4 = jacobian(X4)
    k4 = J4 @ (Q + dt*k3)

    return Q + (dt/6)*(k1 + 2*k2 + 2*k3 + k4)

# =============================
# TRAJECTORY SIMULATION
# =============================
X = X0.copy()
traj = np.zeros((6, N))

for i in range(N):
    traj[:, i] = X
    X = rk4(X)

# Remove transient
traj = traj[:, 5000:]

x, y, z, u, v, w = traj

# =============================
# PLOTTING
# =============================
# =============================
# PLOTTING
# =============================

# 3D plot
fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.plot(x, y, z, linewidth=0.4, color='green')
ax.set_title("6D Hyperchaotic System (x-y-z)")
ax.set_xlabel('x')
ax.set_ylabel('y')
ax.set_zlabel('z')

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.plot(u, v, w, linewidth=0.4, color='green')
ax.set_title("6D Hyperchaotic System (u-v-w)")
ax.set_xlabel('u')
ax.set_ylabel('v')
ax.set_zlabel('w')

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.plot(x,y,u, linewidth=0.4, color='green')
ax.set_title("6D Hyperchaotic System (xyu)")
ax.set_xlabel('x')
ax.set_ylabel('y')
ax.set_zlabel('u')

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.plot(x,y,v, linewidth=0.4,color='green')
ax.set_title("6D Hyperchaotic System (xyv)")
ax.set_xlabel('x')
ax.set_ylabel('y')
ax.set_zlabel('v')

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.plot(x,y,w, linewidth=0.4,color='green')
ax.set_title("6D Hyperchaotic System (xyw)")
ax.set_xlabel('x')
ax.set_ylabel('y')
ax.set_zlabel('w')

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.plot(x,z,u, linewidth=0.4,color='green')
ax.set_title("6D Hyperchaotic System (xzu)")
ax.set_xlabel('x')
ax.set_ylabel('z')
ax.set_zlabel('u')

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.plot(x,z,v, linewidth=0.4,color='green')
ax.set_title("6D Hyperchaotic System (xzv)")
ax.set_xlabel('x')
ax.set_ylabel('z')
ax.set_zlabel('v')

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.plot(x,z,w, linewidth=0.4,color='green')
ax.set_title("6D Hyperchaotic System (xzw)")
ax.set_xlabel('x')
ax.set_ylabel('z')
ax.set_zlabel('w')
# x-y projection
plt.figure()
plt.plot(x, y,color='green')
plt.title("x-y Projection")
plt.xlabel('x')
plt.ylabel('y')

# y-z projection
plt.figure()
plt.plot(y, z,color='green')
plt.title("y-z Projection")
plt.xlabel('y')
plt.ylabel('z')
# y-z projection
plt.figure()
plt.plot(z,u,color='green')
plt.title("z-u Projection")
plt.xlabel('z')
plt.ylabel('u')
# u-v projection
plt.figure()
plt.plot(u, v,color='green')
plt.title("u-v Projection")
plt.xlabel('u')
plt.ylabel('v')

# v-w projection
plt.figure()
plt.plot(v, w,color='green')
plt.title("v-w Projection")
plt.xlabel('v')
plt.ylabel('w')

plt.figure()
plt.plot(z, w,color='green')
plt.title("zw Projection")
plt.xlabel('z')
plt.ylabel('w')

plt.figure()
plt.plot(z, v,color='green')
plt.title("zv Projection")
plt.xlabel('z')
plt.ylabel('v')

# =============================
# LYAPUNOV EXPONENTS
# =============================
X = X0.copy()
dim = 6

Q = np.eye(dim)
LE = np.zeros(dim)

# 🔥 REMOVE TRANSIENT (CRITICAL)
for i in range(100000):
    X = rk4(X)

# LE computation
for i in range(N):
    X = rk4(X)
    Q = rk4_Q(Q, X)

    # QR decomposition
    Q, R = np.linalg.qr(Q)

    LE += np.log(np.abs(np.diag(R)))

# Normalize
LE = LE / (N * dt)

print("\nLyapunov Exponents:")
print(LE)

plt.show()
