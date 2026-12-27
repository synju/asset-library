/* Simpler copies of what is in a room, for drawing it from further away, see detail.py. All points within a few
   millimetres become one, so narrow strips such as rounded edges vanish and flat faces stay where they are. */

#include <math.h>
#include <omp.h>
#include <stdlib.h>
#include <string.h>

typedef struct { int *tri, *kind; int tris; int *from; float *at; int news; } Copy;      /* tri: numbers under 0 are new points, -1 the first */
typedef struct { unsigned long long key; int v; } Key;

static int by_key(const void *a, const void *b) {
    const Key *x = a, *y = b;
    return x->key < y->key ? -1 : x->key > y->key ? 1 : x->v - y->v;
}
static void sort(Key *k, int n) {                /* by eleven bits at a time: far quicker than qsort for many */
    if (n < 3000) { qsort(k, (size_t)n, sizeof(Key), by_key); return; }
    Key *other = malloc(sizeof(Key) * (size_t)n), *a = k, *b = other;
    for (int shift = 0; shift < 64; shift += 11) {
        int many[2049] = {0};
        for (int i = 0; i < n; i++) many[((a[i].key >> shift) & 2047) + 1]++;
        for (int i = 0; i < 2048; i++) many[i + 1] += many[i];
        for (int i = 0; i < n; i++) b[many[(a[i].key >> shift) & 2047]++] = a[i];
        Key *c = a; a = b, b = c;
    }
    if (a != k) memcpy(k, a, sizeof(Key) * (size_t)n);
    free(other);
}
static int top(int *up, int n) { while (up[n] != n) n = up[n] = up[up[n]]; return n; }
static unsigned long long place(const float *p, float size, int island) {
    unsigned long long k = (unsigned)island * 0x9E3779B97F4A7C15ull;
    for (int i = 0; i < 3; i++) k = (k ^ (unsigned long long)(long long)floorf(p[i] / size)) * 0xD6E8FEB86659FD93ull, k ^= k >> 32;
    return k;
}
static float area(const float *a, const float *b, const float *c) {
    float u[3], v[3];
    for (int i = 0; i < 3; i++) u[i] = b[i] - a[i], v[i] = c[i] - a[i];
    float x = u[1] * v[2] - u[2] * v[1], y = u[2] * v[0] - u[0] * v[2], z = u[0] * v[1] - u[1] * v[0];
    return 0.5f * sqrtf(x * x + y * y + z * z);
}

/* One thing, or one piece of a large one. sizes: how near each other points become one, for every copy. */
static void simplify(const float *point, const int *tri, const int *kind, int tris, const float *sizes, int copies, Copy *out) {
    int n = 0, *own = malloc(sizeof(int) * 3 * (size_t)tris);       /* triangles by numbers of its own points */
    Key *key = malloc(sizeof(Key) * 3 * (size_t)tris);
    for (int i = 0; i < 3 * tris; i++) key[i] = (Key){(unsigned)tri[i], i};
    sort(key, 3 * tris);
    int *name = malloc(sizeof(int) * 3 * (size_t)tris);
    for (int i = 0; i < 3 * tris; i++) {
        if (!i || key[i].key != key[i - 1].key) name[n++] = (int)key[i].key;
        own[key[i].v] = n - 1;
    }
    const float **p = malloc(sizeof(float *) * (size_t)n);
    int *up = malloc(sizeof(int) * (size_t)n), *spot = malloc(sizeof(int) * (size_t)n), *isle = malloc(sizeof(int) * (size_t)n), *group = malloc(sizeof(int) * (size_t)n), *whole = malloc(sizeof(int) * (size_t)n);
    float *heavy = calloc((size_t)n, sizeof(float));
    for (int v = 0; v < n; v++) p[v] = point + 9 * (size_t)name[v], up[v] = v, key[v] = (Key){place(p[v], 2e-5f, 0), v};
    sort(key, n);
    for (int i = 0; i < n; i++) spot[key[i].v] = i && key[i].key == key[i - 1].key ? spot[key[i - 1].v] : key[i].v;
    for (int v = 0; v < n; v++) up[top(up, v)] = top(up, spot[v]);
    for (int t = 0; t < tris; t++) {
        const int *c = own + 3 * t;
        up[top(up, c[1])] = top(up, c[0]), up[top(up, c[2])] = top(up, c[0]);
        float a = area(p[c[0]], p[c[1]], p[c[2]]);
        for (int i = 0; i < 3; i++) heavy[c[i]] += a;
    }
    int isles = 0;
    for (int v = 0; v < n; v++) if (top(up, v) == v) group[v] = isles++;
    for (int v = 0; v < n; v++) isle[v] = group[top(up, v)];
    double *had = calloc((size_t)isles, sizeof(double)), *has = malloc(sizeof(double) * (size_t)isles);
    float *low = malloc(sizeof(float) * 6 * (size_t)isles);
    int *many = calloc((size_t)isles, sizeof(int)), *left = malloc(sizeof(int) * (size_t)isles), *level = malloc(sizeof(int) * (size_t)isles);
    for (int i = 0; i < 6 * isles; i++) low[i] = i % 6 < 3 ? 1e9f : -1e9f;
    for (int v = 0; v < n; v++) for (int i = 0; i < 3; i++) {
        float *b = low + 6 * (size_t)isle[v];
        b[i] = fminf(b[i], p[v][i]), b[3 + i] = fmaxf(b[3 + i], p[v][i]);
    }
    for (int t = 0; t < tris; t++) had[isle[own[3 * t]]] += area(p[own[3 * t]], p[own[3 * t + 1]], p[own[3 * t + 2]]), many[isle[own[3 * t]]]++;
    /* what each part is drawn with now: its triangles as they are, or those of an earlier copy */
    int *now = malloc(sizeof(int) * 3 * (size_t)tris), *now_kind = malloc(sizeof(int) * (size_t)tris), *next = malloc(sizeof(int) * 3 * (size_t)tris), *next_kind = malloc(sizeof(int) * (size_t)tris), used = tris, kept = tris;
    float **at = calloc((size_t)copies, sizeof(float *));
    memcpy(now, own, sizeof(int) * 3 * (size_t)tris), memcpy(now_kind, kind, sizeof(int) * (size_t)tris);
    for (int m = 0; m < copies; m++) {
        float size = sizes[m];
        for (int v = 0; v < n; v++) key[v] = (Key){place(p[v], size, isle[v]), v};
        sort(key, n);
        at[m] = malloc(sizeof(float) * 3 * (size_t)n);
        for (int a = 0, b; a < n; a = b) {
            for (b = a; b < n && key[b].key == key[a].key; b++) ;
            int first = key[a].v, second = -1;
            for (int i = a; i < b; i++) if (heavy[key[i].v] > heavy[first]) first = key[i].v;
            for (int i = a; i < b; i++) {        /* the other side of something thin stays apart */
                int v = key[i].v;
                const float *q = p[v] + 3, *w = p[first] + 3;
                group[v] = q[0] * w[0] + q[1] * w[1] + q[2] * w[2] < -0.3f;
                if (group[v] && (second < 0 || heavy[v] > heavy[second])) second = v;
            }
            for (int i = a; i < b; i++) { int v = key[i].v; group[v] = group[v] ? second : first; }
        }
        for (int v = 0; v < n; v++) up[v] = v;
        for (int t = 0; t < tris; t++) for (int i = 0; i < 3; i++) {
            int a = own[3 * t + i], b = own[3 * t + (i + 1) % 3];
            if (group[a] == group[b]) { a = top(up, a), b = top(up, b); if (a != b) { if (heavy[a] > heavy[b]) up[b] = a; else up[a] = b; } }
        }
        for (int v = 0; v < n; v++) {
            whole[v] = top(up, v);
            memcpy(at[m] + 3 * (size_t)v, p[group[v]], 12);
        }
        for (int i = 0; i < isles; i++) has[i] = 0, left[i] = 0;
        for (int t = 0; t < tris; t++) {
            const int *c = own + 3 * t;
            if (group[c[0]] == group[c[1]] || group[c[1]] == group[c[2]] || group[c[0]] == group[c[2]]) continue;
            has[isle[c[0]]] += area(p[group[c[0]]], p[group[c[1]]], p[group[c[2]]]), left[isle[c[0]]]++;
        }
        for (int i = 0; i < isles; i++) {        /* a wire or a rod must not vanish: only what keeps its surface may be simpler */
            const float *b = low + 6 * (size_t)i;
            float long_ = fmaxf(b[3] - b[0], fmaxf(b[4] - b[1], b[5] - b[2]));
            level[i] = long_ < size || (left[i] < 0.75 * many[i] && has[i] > 0.9 * had[i] && has[i] < 1.08 * had[i]);
            if (level[i]) many[i] = left[i];
        }
        int fresh = 0;
        for (int t = 0; t < used; t++) {         /* parts that stay as they were */
            int v = now[3 * t], o = v < n ? v : (v - n) % n;
            if (level[isle[o]]) continue;
            memcpy(next + 3 * (size_t)fresh, now + 3 * (size_t)t, 12), next_kind[fresh++] = now_kind[t];
        }
        for (int t = 0; t < tris; t++) {
            const int *c = own + 3 * t;
            if (!level[isle[c[0]]] || group[c[0]] == group[c[1]] || group[c[1]] == group[c[2]] || group[c[0]] == group[c[2]]) continue;
            for (int i = 0; i < 3; i++) next[3 * fresh + i] = n * (m + 1) + whole[c[i]];
            next_kind[fresh++] = kind[t];
        }
        Copy *o = out + m;
        memset(o, 0, sizeof(Copy));
        o->tris = -1;                            /* no better than the one before */
        int *swap = now; now = next, next = swap; swap = now_kind, now_kind = next_kind, next_kind = swap;
        used = fresh;
        if (fresh > 0.85 * kept) continue;
        kept = fresh, o->tris = fresh, o->tri = malloc(sizeof(int) * 3 * (size_t)(fresh + 1)), o->kind = malloc(sizeof(int) * (size_t)(fresh + 1));
        memcpy(o->kind, now_kind, sizeof(int) * (size_t)fresh);
        int *given = malloc(sizeof(int) * (size_t)n * (size_t)(m + 1));
        memset(given, 0, sizeof(int) * (size_t)n * (size_t)(m + 1));
        o->from = malloc(sizeof(int) * 3 * (size_t)(fresh + 1)), o->at = malloc(sizeof(float) * 9 * (size_t)(fresh + 1));
        for (int i = 0; i < 3 * fresh; i++) {
            int v = now[i];
            if (v < n) { o->tri[i] = name[v]; continue; }
            int own_ = v - n, copy = own_ / n, r = own_ % n;
            if (!given[own_]) {
                o->from[o->news] = name[r], memcpy(o->at + 3 * (size_t)o->news, at[copy] + 3 * (size_t)r, 12);
                given[own_] = -(++o->news);
            }
            o->tri[i] = given[own_];
        }
        free(given);
    }
    for (int m = 0; m < copies; m++) free(at[m]);
    free(at), free(now), free(now_kind), free(next), free(next_kind), free(low), free(many), free(left), free(level), free(had), free(has);
    free(heavy), free(whole), free(group), free(isle), free(spot), free(up), free(p), free(name), free(key), free(own);
}

/* first: where each thing's triangles start, things + 1 numbers. Returns what coarse_take gives away; tris, news: how many of each
   for every thing and copy, tris -1 where the copy before does as well. */
void *coarse(const float *point, const int *tri, const int *kind, const int *first, int things, const float *sizes, int copies, int *tris, int *news) {
    Copy *all = calloc((size_t)things * (size_t)copies, sizeof(Copy));
#pragma omp parallel for schedule(dynamic, 4)
    for (int k = 0; k < things; k++) {
        if (first[k + 1] > first[k]) simplify(point, tri + 3 * (size_t)first[k], kind + first[k], first[k + 1] - first[k], sizes, copies, all + (size_t)k * copies);
        else for (int m = 0; m < copies; m++) all[(size_t)k * copies + m].tris = -1;
        for (int m = 0; m < copies; m++) tris[k * copies + m] = all[(size_t)k * copies + m].tris, news[k * copies + m] = all[(size_t)k * copies + m].news;
    }
    return all;
}

/* All of them one after the other, and gone here. points: how many there were; new ones get the numbers after that. */
void coarse_take(Copy *all, int count, int points, int *tri, int *kind, int *from, float *at) {
    for (int k = 0; k < count; k++) {
        Copy *o = all + k;
        if (o->tris < 0) continue;
        for (int i = 0; i < 3 * o->tris; i++) tri[i] = o->tri[i] < 0 ? points - o->tri[i] - 1 : o->tri[i];
        memcpy(kind, o->kind, sizeof(int) * (size_t)o->tris), memcpy(from, o->from, sizeof(int) * (size_t)o->news), memcpy(at, o->at, sizeof(float) * 3 * (size_t)o->news);
        tri += 3 * (size_t)o->tris, kind += o->tris, from += o->news, at += 3 * (size_t)o->news, points += o->news;
        free(o->tri), free(o->kind), free(o->from), free(o->at);
    }
    free(all);
}

/* How high the highest thing is over each square of the plot: rain falls no lower. Rows of `stride` numbers, x, y, z first. */
void cover(const float *point, int stride, const int *tri, long count, const float *box, int wide, int high, float *out) {
  for (long t = 0; t < count; t++) {
    const float *a = point + (long)stride * tri[3 * t], *b = point + (long)stride * tri[3 * t + 1], *c = point + (long)stride * tri[3 * t + 2];
    const float ax = (a[0] - box[0]) / box[2] - 0.5f, ay = (a[1] - box[1]) / box[2] - 0.5f, bx = (b[0] - box[0]) / box[2] - 0.5f, by = (b[1] - box[1]) / box[2] - 0.5f,
                cx = (c[0] - box[0]) / box[2] - 0.5f, cy = (c[1] - box[1]) / box[2] - 0.5f, area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
    if (fabsf(area) < 1e-6f) continue;             /* upright: covers nothing */
    const int i0 = (int)fmaxf(ceilf(fminf(ax, fminf(bx, cx))), 0), i1 = (int)fminf(floorf(fmaxf(ax, fmaxf(bx, cx))), wide - 1),
              j0 = (int)fmaxf(ceilf(fminf(ay, fminf(by, cy))), 0), j1 = (int)fminf(floorf(fmaxf(ay, fmaxf(by, cy))), high - 1);
    for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) {
      const float u = ((bx - i) * (cy - j) - (by - j) * (cx - i)) / area, v = ((cx - i) * (ay - j) - (cy - j) * (ax - i)) / area, w = 1 - u - v;
      if (u < -1e-4f || v < -1e-4f || w < -1e-4f) continue;
      const float z = u * a[2] + v * b[2] + w * c[2];
      if (z > out[(long)j * wide + i]) out[(long)j * wide + i] = z;
    }
  }
}
