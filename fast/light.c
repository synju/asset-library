/* The last touches to a room for looking at, see live.py. First: evens out the light worked out
   for its points.
   Every item is on its own: its points have no neighbours in another item. */

#include <math.h>
#include <stdlib.h>
#include <string.h>

static void even(int many, int triangles, const int *tri, int base, float *light, float black) {
    float *near = malloc(sizeof(float) * 4 * (size_t)many), *bright = malloc(sizeof(float) * (size_t)many), *around = calloc((size_t)many + 1, sizeof(float));
    char *dark = malloc((size_t)many);
    if (!near || !bright || !dark || !around) goto done;
    for (int k = 0; k < many; k++) dark[k] = light[3 * k] + light[3 * k + 1] + light[3 * k + 2] < black;
    /* 3 times: points inside something else, like the end of a rung in its rail, got nothing. They
       take the light of what is next to them, or the visible part would be dark too.
       4 times: a single dark point, from grain or covered by something small such as a hook on the
       wall, would darken a hand's width around it.
       3 times: stray bright points. 6 times: the grain, but not across the edge of a shadow. */
    for (int pass = 0; pass < 16; pass++) {
        memset(near, 0, sizeof(float) * 4 * (size_t)many);
        if (pass >= 10)
            for (int k = 0; k < many; k++) bright[k] = logf(light[3 * k] + light[3 * k + 1] + light[3 * k + 2] + 1e-6f);
        for (int t = 0; t < triangles; t++)
            for (int n = 0; n < 3; n++) {
                int a = tri[3 * t + n] - base, b = tri[3 * t + (n + 1) % 3] - base;
                float to_a = 1, to_b = 1;
                if (pass < 3) to_a = !dark[b], to_b = !dark[a];
                else if (pass < 7) {
                    float at_a = light[3 * a] + light[3 * a + 1] + light[3 * a + 2], at_b = light[3 * b] + light[3 * b + 1] + light[3 * b + 2];
                    to_a = at_b > 2 * at_a + black, to_b = at_a > 2 * at_b + black;
                    around[a]++, around[b]++;
                } else if (pass >= 10) {
                    float d = (bright[a] - bright[b]) / 0.5f;
                    to_a = to_b = expf(-d * d);
                }
                for (int c = 0; c < 3; c++) near[4 * a + c] += light[3 * b + c] * to_a, near[4 * b + c] += light[3 * a + c] * to_b;
                near[4 * a + 3] += to_a, near[4 * b + 3] += to_b;
            }
        for (int k = 0; k < many; k++) {
            float *l = light + 3 * k, *n = near + 4 * k, w = n[3];
            if (pass < 3) {
                if (!dark[k] || w <= 0) continue;
                for (int c = 0; c < 3; c++) l[c] = n[c] / w;
                dark[k] = 0;
            } else if (pass < 7) {
                if (w > 0 && w >= 0.75f * around[k])
                    for (int c = 0; c < 3; c++) l[c] = n[c] / w;
                around[k] = 0;
            } else if (pass < 10) {
                w = fmaxf(w, 1);
                if (l[0] + l[1] + l[2] > 1.5f * (n[0] + n[1] + n[2]) / w + 1e-9f)
                    for (int c = 0; c < 3; c++) l[c] = n[c] / w;
            } else
                for (int c = 0; c < 3; c++) l[c] = (l[c] + n[c]) / (w + 1);
        }
    }
done:
    free(near), free(bright), free(dark), free(around);
}

/* spots, triangles: where each item's begin, one more than there are items. */
void settle(int items, const int *spots, const int *triangles, const int *tri, float *light, float black) {
#pragma omp parallel for schedule(dynamic)
    for (int k = 0; k < items; k++)
        even(spots[k + 1] - spots[k], triangles[k + 1] - triangles[k], tri + 3 * (size_t)triangles[k], spots[k], light + 3 * (size_t)spots[k], black);
}

/* Moves an item a fraction of a millimetre where one of its flat faces lies in the same plane as
   a face of something else, looking the same way: see apart.py. The first item, the room
   itself, stays. face: way, middle, reach. box: lowest and highest corner. by: the moves. */
void nudge(int items, const int *first, double *face, const double *box, double *by) {
    int total = first[items], *near = malloc(sizeof(int) * (size_t)(total + 1));
    if (!near) return;
    for (int b = 1; b < items; b++)
        for (int a = 0; a < b; a++) {
            const double *p = box + 6 * a, *q = box + 6 * b;
            int apart = 0;
            for (int c = 0; c < 3; c++) apart |= p[c] > q[c + 3] + 0.002 || p[c + 3] < q[c] - 0.002;
            if (apart) continue;
            int many[2] = {0, 0}, *list[2] = {near, near + (first[a + 1] - first[a])};
            for (int s = 0; s < 2; s++) {
                int one = s ? b : a;
                const double *other = s ? p : q;
                for (int k = first[one]; k < first[one + 1]; k++) {
                    const double *f = face + 7 * (size_t)k;
                    double r = f[6] + 0.001;
                    if (f[3] > other[0] - r && f[4] > other[1] - r && f[5] > other[2] - r && f[3] < other[3] + r && f[4] < other[4] + r && f[5] < other[5] + r)
                        list[s][many[s]++] = k;
                }
            }
            double ways[8][3], move[3] = {0, 0, 0};
            int found = 0;
            for (int i = 0; i < many[0]; i++)
                for (int j = 0; j < many[1] && found < 8; j++) {
                    const double *f = face + 7 * (size_t)list[0][i], *g = face + 7 * (size_t)list[1][j];
                    double d[3] = {g[3] - f[3], g[4] - f[4], g[5] - f[5]}, far = f[6] + g[6];
                    if (fabs(d[0] * f[0] + d[1] * f[1] + d[2] * f[2]) > 0.0003 || f[0] * g[0] + f[1] * g[1] + f[2] * g[2] < 0.9999) continue;
                    if (d[0] * d[0] + d[1] * d[1] + d[2] * d[2] > far * far) continue;
                    int known = 0;
                    for (int w = 0; w < found; w++) known |= f[0] * ways[w][0] + f[1] * ways[w][1] + f[2] * ways[w][2] > 0.99;
                    if (known) continue;
                    memcpy(ways[found++], f, sizeof ways[0]);
                    for (int c = 0; c < 3; c++) move[c] += 0.0004 * f[c];
                }
            if (!found) continue;
            for (int c = 0; c < 3; c++) by[3 * b + c] += move[c];
            for (int k = first[b]; k < first[b + 1]; k++)
                for (int c = 0; c < 3; c++) face[7 * (size_t)k + 3 + c] += move[c];
        }
    free(near);
}
