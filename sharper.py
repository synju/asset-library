"""Walls whose light shows no seams, for live.py."""


def panel(self, width, height, thick, material, holes=(), at=(0, 0, 0)):
    """The same wall as kit.Model.panel, of blocks in straight rows. They meet corner to corner,
    so neighbours get the same points, and no seam shows in the light."""
    x0, y0, z0 = at
    xs = sorted({-width / 2, width / 2, *(h[0] for h in holes), *(h[0] + h[2] for h in holes)})
    zs = sorted({0.0, height, *(z for h in holes for z in (h[1], h[1] + h[3]) if 0 < z < height)})
    for left, right in zip(xs, xs[1:]):
        for low, high in zip(zs, zs[1:]):
            x, z = (left + right) / 2, (low + high) / 2
            if min(right - left, high - low) > 1e-6 and not any(h[0] < x < h[0] + h[2] and h[1] < z < h[1] + h[3] for h in holes):
                self.box((right - left, thick, high - low), (x0 + x, y0, z0 + low), material, bevel=0, flow=True)
