import numpy as np

def flame_tower(x, z, height, lean):
    """Flame Towers, Baku. Built from letters."""
    h, a = np.meshgrid(np.linspace(0, 1, 66),
                       np.linspace(0, 2*np.pi, 48))
    w = (1 - h**1.9)**.9 * (.70 + .62*np.sin(2.9*h))
    px = x + 4.4*w*np.cos(a) + lean*h**2.2
    pz = z + 2.7*w*np.sin(a)
    return np.stack([px, height*h, pz], -1), h, a

def fire(h, a, t):
    """Two waves and one palette."""
    wave = np.sin(5*a + 9*h - 4*t)
    wave += np.sin(3*a - 15*h + 7*t)
    return np.clip(1.18 - h + .24*wave, 0, 1)

def data_link(baku, berlin, t):
    """Two offices, one team."""
    s = np.linspace(0, 1, 13000)
    path = baku + (berlin - baku)*s[:, None]
    path[:, 1] += 24*np.sin(np.pi*s)
    packet = np.exp(-7*((9*s - 2.6*t) % 1))
    return path, s, packet

def tv_tower(x, z):
    """TV Tower, Berlin. Shaft, sphere, antenna."""
    y = np.linspace(0, 47, 170)
    r = 1.0 + 2.6*np.exp(-y/2.2) - .012*y
    r = np.where(y > 33, .62 - .04*(y - 33), r)
    r = np.where(y > 38, .22, r)
    ball = np.clip(3.9**2 - (y - 29)**2, 0, None)**.5
    r = np.maximum(r, ball)
    a = np.arange(40) * 2*np.pi/40
    px = x + r[:, None]*np.cos(a)
    pz = z + r[:, None]*np.sin(a)
    py = np.repeat(y[:, None], 40, 1)
    return np.stack([px, py, pz], -1)

def logo(mask, n, rng):
    """Every letter finds its place."""
    y, x = np.nonzero(mask > 128)
    pick = rng.choice(len(x), n, len(x) < n)
    return np.stack([x[pick], y[pick]], -1)

if __name__ == "__main__":
    from film import render
    render(frames=600, fps=30)
    print("Happy New Year 2027")
