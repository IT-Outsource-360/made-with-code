/* Draws thousands of letters per frame into a floating point image.
 *
 * Letters are light: they are added to the picture, so no sorting is needed.
 * A small depth buffer hides the letters that sit behind a building.
 */
#include <math.h>

enum { NO_DEPTH = 0, WRITE_AND_TEST = 1, TEST_ONLY = 2 };

void draw_letters(
    float *image, float *depth, int W, int H, int cell, int n,
    const float *sx, const float *sy, const float *dist, const float *size,
    const float *rgb, const int *letter, const int *solid,
    const float *atlas, const int *offset, const int *atlas_w, const int *atlas_h,
    int min_size, int max_size, int mode, float gap)
{
    int dw = W / cell + 1, dh = H / cell + 1;

    /* Pass 1: remember the nearest solid letter for every small cell. */
    if (mode == WRITE_AND_TEST) {
        for (int i = 0; i < dw * dh; i++) depth[i] = 1e9f;
        for (int i = 0; i < n; i++) {
            if (!solid[i]) continue;
            float r = size[i] * .62f / cell;
            if (r < .6f) r = .6f;
            if (r > 9) r = 9;
            int x0 = (int)floorf(sx[i] / cell - r), x1 = (int)(sx[i] / cell + r);
            int y0 = (int)floorf(sy[i] / cell - r), y1 = (int)(sy[i] / cell + r);
            if (x1 < 0 || y1 < 0 || x0 >= dw || y0 >= dh) continue;
            if (x0 < 0) x0 = 0;
            if (y0 < 0) y0 = 0;
            if (x1 >= dw) x1 = dw - 1;
            if (y1 >= dh) y1 = dh - 1;
            for (int y = y0; y <= y1; y++)
                for (int x = x0; x <= x1; x++) {
                    float *z = depth + y * dw + x;
                    if (dist[i] < *z) *z = dist[i];
                }
        }
    }

    /* Pass 2: add every visible letter to the image. */
    for (int i = 0; i < n; i++) {
        float X = sx[i], Y = sy[i];
        if (X < -40 || Y < -40 || X > W + 40 || Y > H + 40) continue;
        if (mode != NO_DEPTH) {
            int a = (int)(X / cell), b = (int)(Y / cell);
            if (a >= 0 && b >= 0 && a < dw && b < dh &&
                dist[i] > depth[b * dw + a] + gap + .012f * dist[i]) continue;
        }
        float R = rgb[3 * i], G = rgb[3 * i + 1], B = rgb[3 * i + 2];
        if (R + G + B < .004f) continue;

        int h = (int)(size[i] + .5f);
        float gain = 1;
        if (h < min_size) {              /* far letters fade instead of shrinking */
            gain = size[i] / min_size;
            gain *= gain;
            h = min_size;
        }
        if (h > max_size) h = max_size;

        int k = h - min_size, gw = atlas_w[k], gh = atlas_h[k];
        const float *A = atlas + offset[k] + (long)letter[i] * gw * gh;
        float fx = X - gw * .5f, fy = Y - gh * .5f;
        int ix = (int)floorf(fx), iy = (int)floorf(fy);
        float ax = fx - ix, ay = fy - iy;

        /* Bilinear shift keeps slow movement smooth between pixels. */
        for (int y = 0; y <= gh; y++) {
            int yy = iy + y;
            if (yy < 0 || yy >= H) continue;
            for (int x = 0; x <= gw; x++) {
                int xx = ix + x;
                if (xx < 0 || xx >= W) continue;
                float c = 0;
                if (y < gh) {
                    if (x < gw) c += A[y * gw + x] * (1 - ax) * (1 - ay);
                    if (x > 0)  c += A[y * gw + x - 1] * ax * (1 - ay);
                }
                if (y > 0) {
                    if (x < gw) c += A[(y - 1) * gw + x] * (1 - ax) * ay;
                    if (x > 0)  c += A[(y - 1) * gw + x - 1] * ax * ay;
                }
                if (c > .01f) {
                    c *= gain;
                    float *p = image + 3 * (yy * W + xx);
                    p[0] += c * R;
                    p[1] += c * G;
                    p[2] += c * B;
                }
            }
        }
    }
}
