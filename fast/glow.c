/* The soft light of a room for looking at, see glow.py: what comes in from the sky, and what sun and lamps give
   back off walls, floor and things. Worked out for every time of day at once, in a second or two.

   Every site (a place on a surface) looks around once, along a few dozen rays, and keeps what each met. After that
   light is only passed on along those rays, a few times over: that costs next to nothing, so sky, every way the sun
   shines and every kind of lamp are kept apart ("channels"), and a time of day is a sum of them.
   All light here is what a white surface would send back: irradiance / pi. */

#include <immintrin.h>
#include <math.h>
#include <omp.h>
#include <stdlib.h>
#include <string.h>

#define LEAF 8
#define BINS 16
#define SKY -1
#define FAR_GROUND -2
#define NOTHING -3
#define GROUND_BACK 0.25f                    /* of the light on it, what the land beyond the plot gives back */

typedef struct { __m128 lo, hi; } Box;       /* the 4th of lo: first triangle or left child; of hi: how many, 0 for a branch */
/* What a ray runs through: each branch has up to eight boxes, each leaf up to eight triangles, all looked at in one go. */
typedef struct { float side[6][8]; int child[8]; } Fork;             /* side: lowest x, y, z, then highest; child: a fork, or -1 - its leaf */
typedef struct { float p[3][8], e[3][8], f[3][8]; int id[8]; } Leaf;  /* one corner and the two edges from it; id: -1 where there is none */
typedef struct { Fork *fork; Leaf *leaf; int forks, leaves; } Tree;
typedef struct { Box *node; int used; } Pairs;                       /* the same tree first, in twos */

static inline int bits(__m128 v) { return _mm_extract_epi32(_mm_castps_si128(v), 3); }
static inline __m128 with(__m128 v, int k) { return _mm_castsi128_ps(_mm_insert_epi32(_mm_castps_si128(v), k, 3)); }

/* ---- the tree of boxes ------------------------------------------------------------ */

typedef struct { __m128 lo, hi, mid; } Item;

static float skin(__m128 lo, __m128 hi) {
    float d[4];
    _mm_storeu_ps(d, _mm_sub_ps(hi, lo));
    return d[0] * d[1] + d[1] * d[2] + d[2] * d[0];
}

static void grow(Pairs *t, const Item *item, int *order, int first, int count, int me) {
    __m128 lo = _mm_set1_ps(1e30f), hi = _mm_set1_ps(-1e30f), a = lo, b = hi;
    for (int k = first; k < first + count; k++) {
        const Item *i = item + order[k];
        lo = _mm_min_ps(lo, i->lo), hi = _mm_max_ps(hi, i->hi), a = _mm_min_ps(a, i->mid), b = _mm_max_ps(b, i->mid);
    }
    if (count <= LEAF) { t->node[me].lo = with(lo, first), t->node[me].hi = with(hi, count); return; }
    float from[4], wide[4];
    _mm_storeu_ps(from, a), _mm_storeu_ps(wide, _mm_sub_ps(b, a));
    int axis = wide[1] > wide[0] ? 1 : 0, half = first + count / 2;
    if (wide[2] > wide[axis]) axis = 2;
    if (wide[axis] > 1e-7f) {
        Box bin[BINS]; int many[BINS] = {0};
        for (int k = 0; k < BINS; k++) bin[k].lo = _mm_set1_ps(1e30f), bin[k].hi = _mm_set1_ps(-1e30f);
        float scale = BINS * 0.99999f / wide[axis];
#define BIN(k) ((int)((((const float *)&item[order[k]].mid)[axis] - from[axis]) * scale))
        for (int k = first; k < first + count; k++) {
            int n = BIN(k);
            many[n]++, bin[n].lo = _mm_min_ps(bin[n].lo, item[order[k]].lo), bin[n].hi = _mm_max_ps(bin[n].hi, item[order[k]].hi);
        }
        float right[BINS], best = 1e30f; int cut = -1, n = 0;
        __m128 l = _mm_set1_ps(1e30f), h = _mm_set1_ps(-1e30f);
        for (int k = BINS - 1; k > 0; k--) n += many[k], l = _mm_min_ps(l, bin[k].lo), h = _mm_max_ps(h, bin[k].hi), right[k] = n ? n * skin(l, h) : 0;
        l = _mm_set1_ps(1e30f), h = _mm_set1_ps(-1e30f), n = 0;
        for (int k = 0; k < BINS - 1; k++) {
            n += many[k], l = _mm_min_ps(l, bin[k].lo), h = _mm_max_ps(h, bin[k].hi);
            float cost = (n ? n * skin(l, h) : 0) + right[k + 1];
            if (n && n < count && cost < best) best = cost, cut = k;
        }
        if (cut >= 0) {
            int i = first, j = first + count - 1;
            while (i <= j) if (BIN(i) <= cut) i++; else { int o = order[i]; order[i] = order[j]; order[j--] = o; }
            if (i > first && i < first + count) half = i;
        }
    }
    int child;
#pragma omp atomic capture
    { child = t->used; t->used += 2; }
    t->node[me].lo = with(lo, child), t->node[me].hi = with(hi, 0);
#pragma omp task if (count > 20000)
    grow(t, item, order, first, half - first, child);
#pragma omp task if (count > 20000)
    grow(t, item, order, half, first + count - half, child + 1);
#pragma omp taskwait
}

/* Makes one fork of a box of twos: its two halves, the largest of them opened again and again, until there are eight. */
static void widen(const Pairs *from, Tree *t, const float *point, int step, const int *tri, const int *order, int me, int into) {
    int all[8], many = 1;
    all[0] = me;
    while (many < 8) {
        int best = -1; float most = -1;
        for (int k = 0; k < many; k++) if (!bits(from->node[all[k]].hi)) { float a = skin(from->node[all[k]].lo, from->node[all[k]].hi); if (a > most) most = a, best = k; }
        if (best < 0) break;
        int child = bits(from->node[all[best]].lo);
        all[best] = child, all[many++] = child + 1;
    }
    Fork *fork = t->fork + into;
    int below[8];
    for (int k = 0; k < 8; k++) {
        for (int c = 0; c < 6; c++) fork->side[c][k] = c < 3 ? 1e30f : -1e30f;
        fork->child[k] = -1, below[k] = -1;
        if (k >= many) continue;
        const Box *b = from->node + all[k];
        float lo[4], hi[4];
        _mm_storeu_ps(lo, b->lo), _mm_storeu_ps(hi, b->hi);
        for (int c = 0; c < 3; c++) fork->side[c][k] = lo[c], fork->side[3 + c][k] = hi[c];
        int first = bits(b->lo), count = bits(b->hi), at;
        if (!count) {
#pragma omp atomic capture
            { at = t->forks; t->forks += 1; }
            fork->child[k] = at, below[k] = at;
            continue;
        }
#pragma omp atomic capture
        { at = t->leaves; t->leaves += 1; }
        fork->child[k] = -1 - at;
        Leaf *leaf = t->leaf + at;
        memset(leaf, 0, sizeof *leaf);
        for (int m = 0; m < 8; m++) {
            leaf->id[m] = m < count ? order[first + m] : -1;
            if (m >= count) continue;
            const int *v = tri + 3 * (size_t)order[first + m];
            for (int c = 0; c < 3; c++) {
                float o = point[(size_t)step * v[0] + c];
                leaf->p[c][m] = o, leaf->e[c][m] = point[(size_t)step * v[1] + c] - o, leaf->f[c][m] = point[(size_t)step * v[2] + c] - o;
            }
        }
    }
    for (int k = 0; k < 8; k++) if (below[k] >= 0) {
#pragma omp task if (into < 4096)
        widen(from, t, point, step, tri, order, all[k], below[k]);
    }
#pragma omp taskwait
}

static Tree plant(const float *point, int step, const int *tri, int tris) {
    Pairs pairs = {_mm_malloc(sizeof(Box) * 2 * (size_t)tris, 64), 1};
    Item *item = _mm_malloc(sizeof(Item) * (size_t)tris, 64);
    int *order = malloc(sizeof(int) * (size_t)tris);
#pragma omp parallel for
    for (int k = 0; k < tris; k++) {
        __m128 v[3];
        for (int c = 0; c < 3; c++) { const float *p = point + (size_t)step * tri[3 * (size_t)k + c]; v[c] = _mm_setr_ps(p[0], p[1], p[2], 0); }
        item[k].lo = _mm_min_ps(v[0], _mm_min_ps(v[1], v[2])), item[k].hi = _mm_max_ps(v[0], _mm_max_ps(v[1], v[2]));
        item[k].mid = _mm_add_ps(item[k].lo, item[k].hi), order[k] = k;
    }
#pragma omp parallel
#pragma omp single
    grow(&pairs, item, order, 0, tris, 0);
    _mm_free(item);
    size_t leaves = 0;
#pragma omp parallel for reduction(+ : leaves)
    for (int k = 0; k < pairs.used; k++) leaves += bits(pairs.node[k].hi) > 0;
    Tree t = {_mm_malloc(sizeof(Fork) * (leaves + 1), 64), _mm_malloc(sizeof(Leaf) * (leaves + 1), 64), 1, 0};
#pragma omp parallel
#pragma omp single
    widen(&pairs, &t, point, step, tri, order, 0, 0);
    _mm_free(pairs.node), free(order);
    return t;
}
static void fell(Tree *t) { _mm_free(t->fork), _mm_free(t->leaf); }

/* ---- everything about the room ---------------------------------------------------- */

typedef struct {
    const float *point; const int *tri, *tri_kind, *site_of;          /* point: 9 numbers each; site_of: every point's site */
    const float *clear;                                               /* for each kind of material: how much light goes through, 0 for solid */
    const float *probe, *back;                                        /* sites: place, way, size; what each gives back, 3 numbers */
    const unsigned char *out;                                         /* is a site outside? */
    const float *gate;                                                /* windows and open doors: middle, way in, half its width, half its height */
    const float *sun;                                                 /* the way each shines, and how many times stronger it is outside */
    const float *spot;                                                /* places on what shines: place, way, light x area (3) */
    const int *lamp;                                                  /* for each lamp: its first spot, how many, which channel, does the viewer draw its light itself */
    const unsigned char *flat;                                        /* is a site on a flat surface of panes.py? Then what comes straight in at windows is kept apart */
    const float *shed;                                                /* other buildings one can go into: lowest and highest corner */
    const float *door;                                                /* their open doors, as in gate */
    int tris, kinds, sites, gates, suns, lamps, groups, drone_tri, drone_site, drone_end, bounces, sheds, doors;
    int rough;                                                        /* few looks, for a light that is soon there: the same places get a better one later */
    int *cell;                                                        /* worked out here: which cell a site is in, see gather */
} Room;

typedef struct { unsigned long long s; } Dice;
static inline float roll(Dice *d) { d->s ^= d->s << 13, d->s ^= d->s >> 7, d->s ^= d->s << 17; return (float)(d->s >> 40) / 16777216.0f; }

typedef struct { int tri; float u, v, far; } Hit;

/* The nearest triangle along a ray, light going through glass as it comes; any: whichever is met first will do. */
static Hit cast(const Room *r, const Tree *t, const float *from, const float *way, float limit, int last, int any, Dice *dice) {
    Hit hit = {-1, 0, 0, limit};
    struct { int node; float where; } stack[128];
    int top = 0, near[3];
    __m256 o[3], over[3], w[3];
    for (int i = 0; i < 3; i++) {
        float one = 1 / (fabsf(way[i]) > 1e-9f ? way[i] : copysignf(1e-9f, way[i]));
        o[i] = _mm256_set1_ps(from[i]), w[i] = _mm256_set1_ps(way[i]), over[i] = _mm256_set1_ps(one), near[i] = one < 0 ? 3 : 0;
    }
    const __m256 none = _mm256_setzero_ps(), whole = _mm256_set1_ps(1), slack = _mm256_set1_ps(1.00001f);
    stack[top].node = 0, stack[top++].where = 0;
    while (top) {
        top--;
        if (stack[top].where >= hit.far) continue;
        int node = stack[top].node;
        if (node >= 0) {
            const Fork *n = t->fork + node;
            __m256 in = none, out = _mm256_set1_ps(1e30f);
            for (int i = 0; i < 3; i++) {
                in = _mm256_max_ps(in, _mm256_mul_ps(_mm256_sub_ps(_mm256_load_ps(n->side[i + near[i]]), o[i]), over[i]));
                out = _mm256_min_ps(out, _mm256_mul_ps(_mm256_sub_ps(_mm256_load_ps(n->side[i + 3 - near[i]]), o[i]), over[i]));
            }
            int met_ = _mm256_movemask_ps(_mm256_and_ps(_mm256_cmp_ps(in, _mm256_mul_ps(out, slack), _CMP_LE_OQ), _mm256_cmp_ps(in, _mm256_set1_ps(hit.far), _CMP_LT_OQ)));
            float at[8];
            _mm256_storeu_ps(at, in);
            int base = top;
            for (; met_; met_ &= met_ - 1) {                         /* the nearest goes on top */
                int k = __builtin_ctz((unsigned)met_), m = top++;
                for (; m > base && stack[m - 1].where < at[k]; m--) stack[m] = stack[m - 1];
                stack[m].node = n->child[k], stack[m].where = at[k];
            }
            continue;
        }
        const Leaf *c = t->leaf + (-1 - node);
        __m256 e[3], f[3], g[3];
        for (int i = 0; i < 3; i++) e[i] = _mm256_load_ps(c->e[i]), f[i] = _mm256_load_ps(c->f[i]), g[i] = _mm256_sub_ps(o[i], _mm256_load_ps(c->p[i]));
#define ACROSS(a, b, i) _mm256_fmsub_ps(a[(i + 1) % 3], b[(i + 2) % 3], _mm256_mul_ps(a[(i + 2) % 3], b[(i + 1) % 3]))
#define ALONG(a, b) _mm256_fmadd_ps(a[0], b[0], _mm256_fmadd_ps(a[1], b[1], _mm256_mul_ps(a[2], b[2])))
        __m256 h[3] = {ACROSS(w, f, 0), ACROSS(w, f, 1), ACROSS(w, f, 2)}, q[3] = {ACROSS(g, e, 0), ACROSS(g, e, 1), ACROSS(g, e, 2)};
        __m256 d = ALONG(e, h), part = _mm256_div_ps(whole, d), u = _mm256_mul_ps(ALONG(g, h), part), v = _mm256_mul_ps(ALONG(w, q), part), far = _mm256_mul_ps(ALONG(f, q), part);
        __m256 good = _mm256_and_ps(_mm256_cmp_ps(d, none, _CMP_NEQ_OQ), _mm256_and_ps(_mm256_cmp_ps(u, none, _CMP_GE_OQ), _mm256_cmp_ps(v, none, _CMP_GE_OQ)));
        good = _mm256_and_ps(good, _mm256_and_ps(_mm256_cmp_ps(_mm256_add_ps(u, v), whole, _CMP_LE_OQ), _mm256_and_ps(_mm256_cmp_ps(far, none, _CMP_GE_OQ), _mm256_cmp_ps(far, _mm256_set1_ps(hit.far), _CMP_LT_OQ))));
        int all = _mm256_movemask_ps(good);
        if (!all) continue;
        float us[8], vs[8], fars[8];
        _mm256_storeu_ps(us, u), _mm256_storeu_ps(vs, v), _mm256_storeu_ps(fars, far);
        for (; all; all &= all - 1) {
            int k = __builtin_ctz((unsigned)all), id = c->id[k];
            if (id < 0 || id >= last || fars[k] >= hit.far) continue;
            float through = r->clear[r->tri_kind[id]];
            if (through > 0 && roll(dice) < through) continue;
            hit = (Hit){id, us[k], vs[k], fars[k]};
            if (any) return hit;
        }
    }
    return hit;
}

static inline float dot(const float *a, const float *b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

/* Which site a ray ends at: one of the corners of what it met, the nearest most often. */
static int met(const Room *r, const Hit *h, const float *way, Dice *dice) {
    if (h->tri < 0) return way[2] > 0 ? SKY : FAR_GROUND;
    float k = roll(dice);
    int corner = k < h->u ? 1 : k < h->u + h->v ? 2 : 0, site = r->site_of[r->tri[3 * (size_t)h->tri + corner]];
    return !(r->out[site] & 2) && dot(r->probe + 7 * (size_t)site + 3, way) > 0.35f ? NOTHING : site;       /* its dark side; leaves have none */
}

typedef struct { int *site; float *share; int *first, *rest, *pane; int used, room; } Seen;     /* what a lot of sites saw */

static void keep(const Room *r, Seen *s, int site, float share) {
    if (site == NOTHING || share <= 0) return;
    if (site >= 0) site = r->cell[site];
    if (s->used == s->room) {
        s->room *= 2;
        s->site = realloc(s->site, sizeof(int) * (size_t)s->room), s->share = realloc(s->share, sizeof(float) * (size_t)s->room);
    }
    s->site[s->used] = site, s->share[s->used++] = share;
}

/* far: only if it gets that far. */
static int inside_gate(const float *g, const float *from, const float *way, float far) {
    float d = dot(way, g + 3);
    if (fabsf(d) < 1e-6f) return 0;
    float to[3] = {g[0] - from[0], g[1] - from[1], g[2] - from[2]}, t = dot(to, g + 3) / d;
    if (t < 0 || t > far) return 0;
    float at[3] = {way[0] * t - to[0], way[1] * t - to[1], way[2] * t - to[2]};
    return fabsf(dot(at, g + 6)) <= dot(g + 6, g + 6) && fabsf(dot(at, g + 9)) <= dot(g + 9, g + 9);
}

#define BEFORE(behind) (0.1f / fmaxf(behind, 0.2f))        /* how far before the middle of a window its bars and its glass begin, along a ray */
/* What would come straight in at a window if nothing in the room stood in the way: looked at from just before it. */
static void bare(const Room *r, const Tree *t, const float *p, const float *o, const float *to, float wide, int last, Seen *s, Dice *dice) {
    const int SPOTS = r->rough ? 6 : 32;
    const float *n = p + 3;
    for (int m = 0; m < SPOTS; m++) {
        float a = 0.7548777f * (m + 1), b = 0.5698403f * (m + 1), way[3];
        a = 2 * (a - floorf(a)) - 1, b = 2 * (b - floorf(b)) - 1;
        for (int c = 0; c < 3; c++) way[c] = to[c] + a * o[6 + c] + b * o[9 + c];
        float f2 = dot(way, way), f = sqrtf(f2);
        for (int c = 0; c < 3; c++) way[c] /= f;
        float front = dot(way, n), behind = -dot(way, o + 3);
        if (front <= 0 || behind <= 0.01f) continue;
        float from[3], on = fmaxf(f - BEFORE(behind), 0.0f);
        for (int c = 0; c < 3; c++) from[c] = p[c] + way[c] * on;
        Hit h = cast(r, t, from, way, 200, last, 0, dice);
        keep(r, s, met(r, &h, way, dice), front * behind * wide / (3.14159f * fmaxf(f2, 0.02f) * SPOTS));
    }
}

/* Which of the other buildings a place is in, counted from 1; 0: none. */
static int within(const Room *r, const float *p) {
    for (int g = 0; g < r->sheds; g++) {
        const float *b = r->shed + 6 * g;
        int in = 1;
        for (int c = 0; c < 3; c++) in &= p[c] > b[c] && p[c] < b[3 + c];
        if (in) return g + 1;
    }
    return 0;
}

#define MANY_GATES 64
#define LOT 2048
static void look(const Room *r, const Tree *t, int k, Seen *s, Dice *dice) {
    const float *p = r->probe + 7 * (size_t)k, *n = p + 3;
    int last = k >= r->drone_site && k < r->drone_end ? r->tris : r->drone_tri, owned = 0, well = r->flat[k] && !r->out[k], shed = r->out[k] ? within(r, p) : 0, inside = !r->out[k] || shed;
    const float *own[MANY_GATES];
    /* A window is a small part of what is seen, but nearly all the light: so it is looked at on purpose, unless it is so near that it is not small. */
    if (inside)
        for (int g = 0; g < (shed ? r->doors : r->gates) && owned < MANY_GATES; g++) {
            const float *o = (shed ? r->door : r->gate) + 12 * g;
            float to[3] = {o[0] - p[0], o[1] - p[1], o[2] - p[2]}, d2 = dot(to, to), d = sqrtf(d2), back = -dot(to, o + 3) / d;
            float wide = 4 * sqrtf(dot(o + 6, o + 6) * dot(o + 9, o + 9));
            if (shed && within(r, o) != shed) continue;
            if (back <= 0.02f && !well) continue;
            if (!well && wide * back > 1.2f * d2) continue;
            float ahead = dot(to, n) / d, slack = sqrtf(wide) / d;
            if (ahead < -slack) { own[owned++] = o; continue; }
            float share = wide * back * fmaxf(ahead, 0.1f) / (3.14159f * d2);
            int many = shed ? p[6] > 0.02f ? 14 + (int)fminf(share * 100, 18) : 5
                     : p[6] > 0.02f ? (3 + (int)fminf(share * 100, 13)) * (n[2] < -0.9f ? 4 : 1) : 1;      /* ceilings look at the sunny ground outside: patchy, so look well; from a shed that is all one sees */
            float sure = shed ? 1 : fminf(0.15f + share * (p[6] > 0.02f ? 200 : 60), 1);      /* a faint one is only looked at now and then, and counts for more */
            if (roll(dice) >= sure) { own[owned++] = o; continue; }
            own[owned++] = o;
            if (r->rough) many = (many + 3) / 4;
            float a0 = 0.7548777f * (k & 4095) + 0.31f * g, b0 = 0.5698403f * (k & 4095) + 0.47f * g;            /* neighbours look at other parts of it, so together they see all */
            for (int m = 0; m < many; m++) {
                float a = a0 + 0.5f * (m & 1) + 0.6180340f * m, b = b0 + (float)m / many, way[3];
                a = 2 * (a - floorf(a)) - 1, b = 2 * (b - floorf(b)) - 1;
                for (int c = 0; c < 3; c++) way[c] = to[c] + a * o[6 + c] + b * o[9 + c];
                float f2 = dot(way, way), f = sqrtf(f2);
                for (int c = 0; c < 3; c++) way[c] /= f;
                float front = dot(way, n), behind = -dot(way, o + 3);
                if (front <= 0 || behind <= 0) continue;
                Hit h = cast(r, t, p, way, 200, last, 0, dice);
                if (h.tri >= 0 && h.far < f) continue;                    /* that is counted below */
                keep(r, s, met(r, &h, way, dice), front * behind * wide / (3.14159f * f2 * many * sure));
            }
        }
    s->rest[k % LOT] = s->used;
    int many = !inside ? (p[6] > 0.02f ? 12 : 5) : p[6] > 0.03f ? n[2] < -0.9f ? 64 : 40 : p[6] > 0.015f ? 16 : 6, near = 0;       /* where places are close together they even each other out */
    if (r->rough) many = many > 12 ? many / 4 : 3;
    float side[3], up[3], a = roll(dice), e = roll(dice), z = fabsf(n[2]) < 0.9f ? 1 : 0;
    side[0] = n[1] * z, side[1] = n[2] * (1 - z) - n[0] * z, side[2] = -n[1] * (1 - z);
    float l = 1 / sqrtf(dot(side, side) + 1e-20f);
    for (int c = 0; c < 3; c++) side[c] *= l;
    up[0] = n[1] * side[2] - n[2] * side[1], up[1] = n[2] * side[0] - n[0] * side[2], up[2] = n[0] * side[1] - n[1] * side[0];
    for (int again = 0; again < 2; again++) {
        int shut = 0;
        for (int m = 0; m < many; m++) {
            float u = (m + e - floorf(e)) / many, q = sqrtf(u), h = sqrtf(1 - u), turn = 6.2831853f * (a + 0.6180340f * m), x = q * cosf(turn), y = q * sinf(turn), way[3];
            for (int c = 0; c < 3; c++) way[c] = side[c] * x + up[c] * y + n[c] * h;
            Hit hit = cast(r, t, p, way, 200, last, 0, dice);
            if ((near += hit.far < 0.015f) == 4 && m == 3 && many > 4 && !again && !(r->out[k] & 2)) return;      /* covered by something: nobody sees this */
            shut += hit.tri >= 0 && hit.far < 2.5f;
            int site = met(r, &hit, way, dice), twice = 0;
            if (site != NOTHING && (site < 0 || r->out[site]))
                for (int g = 0; g < owned && !twice; g++) twice = inside_gate(own[g], p, way, shed ? hit.far : 1e9f);
            if (!twice) keep(r, s, site, 1.0f / many);
        }
        /* Outside most see the open sky, and few looks are enough. In a car, under a table or between crates the light comes in
           at a small place, which few of so few find: once more, better. */
        if (again || r->rough || inside || r->out[k] & 2 || p[6] <= 0.02f || shut < 0.7f * many) break;
        s->used = s->rest[k % LOT], many = 48;
    }
}

#define CELL 0.07f                           /* metres: places this near each other, facing alike, are one when light goes round */
#define ASKED 3                              /* of the places in a cell, how many say what it gets back */

/* Puts every site in a cell. asked: is it one of those that speak for theirs? Returns how many cells. */
static int gather(const Room *r, int *cell, unsigned char *asked) {
    unsigned size = 1;
    while (size < 2 * (unsigned)r->sites) size *= 2;
    unsigned long long *name = malloc(sizeof *name * (size_t)r->sites), *key = calloc(size, sizeof *key);
    int *number = malloc(sizeof(int) * size), *many = calloc((size_t)r->sites, sizeof(int)), used = 0;
#pragma omp parallel for
    for (int k = 0; k < r->sites; k++) {
        const float *p = r->probe + 7 * (size_t)k;
        int axis = fabsf(p[4]) > fabsf(p[3]) ? 1 : 0;
        if (fabsf(p[5]) > fabsf(p[3 + axis])) axis = 2;
        unsigned long long n = 1 + 2 * (unsigned)axis + (p[3 + axis] > 0) + 8 * (r->out[k] & 1);
        for (int c = 0; c < 3; c++) n = n << 16 | (unsigned short)(int)floorf(p[c] / CELL);
        name[k] = n;
    }
    for (int k = 0; k < r->sites; k++) {
        unsigned at = (unsigned)((name[k] * 0x9E3779B97F4A7C15ull) >> 32) & (size - 1);
        while (key[at] && key[at] != name[k]) at = (at + 1) & (size - 1);
        if (!key[at]) key[at] = name[k], number[at] = used++;
        cell[k] = number[at], asked[k] = many[cell[k]]++ < ASKED;
    }
    free(name), free(key), free(number), free(many);
    return used;
}

/* Evens out the light: neighbours on the same thing hardly differ, but for grain. Places inside something else got
   nothing: they take the light of what is next to them, and so does a lone dark or bright one. */
static void even(const Room *r, float *light, int channels, const float *black) {
    int n = r->sites, *first = calloc((size_t)n + 2, sizeof(int)), wide = 3 * channels;
    for (size_t t = 0; t < 3 * (size_t)r->tris; t++) first[r->site_of[r->tri[t]] + 2] += 2;
    for (int k = 0; k < n; k++) first[k + 2] += first[k + 1];
    int *near = malloc(sizeof(int) * (size_t)first[n + 1] + 4), *many = malloc(sizeof(int) * (size_t)n);
    for (int t = 0; t < r->tris; t++) {
        int c[3];
        for (int i = 0; i < 3; i++) c[i] = r->site_of[r->tri[3 * (size_t)t + i]];
        for (int i = 0; i < 3; i++) near[first[c[i] + 1]++] = c[(i + 1) % 3], near[first[c[i] + 1]++] = c[(i + 2) % 3];
    }
#pragma omp parallel for schedule(static, 4096)
    for (int k = 0; k < n; k++) {
        int *a = near + first[k], count = first[k + 1] - first[k], kept = 0;
        for (int i = 0; i < count; i++) {
            int same = a[i] == k;
            for (int j = 0; j < kept && !same; j++) same = a[j] == a[i];
            if (!same && kept < 12) a[kept++] = a[i];
        }
        many[k] = kept;
    }
    float *next = malloc(sizeof(float) * (size_t)wide * (size_t)n), *bright = malloc(sizeof(float) * (size_t)channels * (size_t)n), *now = light;
    for (int pass = 0; pass < (r->rough ? 10 : 16); pass++) {
        if (r->rough == 2 && (pass < 2 || pass == 3 || pass == 9)) continue;       /* in a hurry */
        const float *from = now; float *to = next;
#pragma omp parallel for schedule(static)
        for (int k = 0; k < n; k++)
            for (int m = 0; m < channels; m++) { const float *l = from + (size_t)wide * k; bright[(size_t)channels * k + m] = l[m] + l[m + channels] + l[m + 2 * channels] + 1e-9f; }
#pragma omp parallel for schedule(static, 4096)
        for (int k = 0; k < n; k++) {
            const float *mine = bright + (size_t)channels * k, *l = from + (size_t)wide * k;
            float sum[wide], all[channels], w[channels], more[channels];
            for (int m = 0; m < channels; m++) all[m] = pass < 5 ? 1e-12f : 1, more[m] = 0;
            for (int c = 0; c < wide; c++) sum[c] = pass < 5 ? 0 : l[c];
            for (int i = 0; i < many[k]; i++) {
                int o = near[first[k] + i];
                const float *b = bright + (size_t)channels * o, *v = from + (size_t)wide * o;
                if (pass < 3)
#pragma omp simd
                    for (int m = 0; m < channels; m++) w[m] = b[m] > 2 * mine[m] + black[m], more[m] += w[m];
                else if (pass < 5)
#pragma omp simd
                    for (int m = 0; m < channels; m++) w[m] = 1, more[m] += b[m] * 1.35f < mine[m];
                else
#pragma omp simd
                    for (int m = 0; m < channels; m++) { float d = (b[m] - mine[m]) / (b[m] + mine[m]); w[m] = 1 / (1 + 12 * d * d); }
#pragma omp simd
                for (int m = 0; m < channels; m++) sum[m] += w[m] * v[m], sum[m + channels] += w[m] * v[m + channels], sum[m + 2 * channels] += w[m] * v[m + 2 * channels], all[m] += w[m];
            }
            float *out = to + (size_t)wide * k;
            for (int m = 0; m < channels; m++) {
                int take = pass >= 5 || (more[m] > 0 && ((pass < 3 && mine[m] < black[m]) || more[m] >= 0.7f * many[k]));
                for (int c = 0; c < 3; c++) out[m + c * channels] = take ? sum[m + c * channels] / all[m] : l[m + c * channels];
            }
        }
        next = now, now = to;
    }
    if (now != light) memcpy(light, now, sizeof(float) * (size_t)wide * (size_t)n), next = now;
    free(first), free(near), free(many), free(next), free(bright);
}

#define FEW_SITES 60
/* Where sites lie close together each looks at little, as they even each other out. A small thing by itself, such as a switch or a
   screw, has no others: its few looks showed, so that the plate of a white switch was darker than its buttons. Indoors such sites
   look as well as large ones do. Returns the probes with their sizes changed for that. */
static float *alone(const Room *r) {
    int n = r->sites, *up = malloc(sizeof(int) * (size_t)n), *many = calloc((size_t)n, sizeof(int));
    float *probe = malloc(7 * sizeof(float) * (size_t)n);
    memcpy(probe, r->probe, 7 * sizeof(float) * (size_t)n);
    for (int k = 0; k < n; k++) up[k] = k;
#define TOP(k) ({ int t_ = (k); while (up[t_] != t_) t_ = up[t_] = up[up[t_]]; t_; })
    for (size_t t = 0; t < (size_t)r->tris; t++) {
        const int *v = r->tri + 3 * t;
        int a = TOP(r->site_of[v[0]]), b = TOP(r->site_of[v[1]]), c = TOP(r->site_of[v[2]]), least = a < b ? a : b;
        if (c < least) least = c;
        up[a] = up[b] = up[c] = least;
    }
    for (int k = 0; k < n; k++) many[TOP(k)]++;
    for (int k = 0; k < n; k++) if (!r->out[k] && many[TOP(k)] <= FEW_SITES) probe[7 * (size_t)k + 6] = fmaxf(probe[7 * (size_t)k + 6], 0.031f);
    free(up), free(many);
    return probe;
}

#define NEARBY 2.0f                          /* metres: further away things do not count for shade */
/* How open the ground is, 0 to 255, for squares of a few centimetres: the sites are too far apart there to show what
   things standing on it take of the sky. field: lowest corner and side of a square. */
static void shades(const Room *r, const Tree *t, const float *field, int wide, int high, unsigned char *open_) {
    const int looks = r->rough == 2 ? 4 : r->rough ? 8 : 40;
    unsigned char *raw = malloc((size_t)wide * (size_t)high);
#pragma omp parallel for schedule(dynamic, 8)
    for (int y = 0; y < high; y++) {
        unsigned int mode = _mm_getcsr();
        _mm_setcsr(mode | 0x8040);
        for (int x = 0; x < wide; x++) {
            Dice dice = {((unsigned long long)y * 1000003u + (unsigned)x) * 0x9E3779B97F4A7C15ull | 1};
            roll(&dice), roll(&dice);
            float from[3] = {field[0] + (x + 0.5f) * field[2], field[1] + (y + 0.5f) * field[2], 0.1f}, down[3] = {0, 0, -1}, up[3] = {0, 0, 1}, shut = 0;
            Hit under = cast(r, t, from, down, 0.3f, r->drone_tri, 0, &dice);
            /* In something solid, such as a heap of sand: what is seen there is its top, so that is what gets the shade.
               Heaps may be in one another, so on until nothing above faces up. */
            int within = 0;
            for (int m = 0; m < 6; m++) {
                Hit over = cast(r, t, from, up, 0.25f, r->drone_tri, 0, &dice);
                if (over.tri < 0 || r->probe[7 * (size_t)r->site_of[r->tri[3 * (size_t)over.tri]] + 5] < 0.3f) break;
                from[2] += over.far + 0.004f, within = 1;
            }
            if (!within) from[2] += 0.004f - (under.tri < 0 ? 0.1f : under.far);
            float a = roll(&dice), e = roll(&dice);
            for (int m = 0; m < looks; m++) {
                float u = (m + e) / looks, q = sqrtf(u), turn = 6.2831853f * (a + 0.6180340f * m), way[3] = {q * cosf(turn), q * sinf(turn), sqrtf(1 - u)};
                Hit h = cast(r, t, from, way, NEARBY, r->drone_tri, 0, &dice);
                if (h.tri >= 0) shut += 1 - h.far / NEARBY;
            }
            raw[(size_t)y * wide + x] = (unsigned char)(255 * (1 - shut / looks) + 0.5f);
        }
        _mm_setcsr(mode);
    }
#pragma omp parallel for
    for (int y = 0; y < high; y++) for (int x = 0; x < wide; x++) {
        int sum = 0, all = 0;
        for (int b = y > 0 ? y - 1 : 0; b <= y + 1 && b < high; b++) for (int a = x > 0 ? x - 1 : 0; a <= x + 1 && a < wide; a++) {
            int w = (a == x ? 2 : 1) * (b == y ? 2 : 1);
            sum += w * raw[(size_t)b * wide + a], all += w;
        }
        open_[(size_t)y * wide + x] = (unsigned char)((sum + all / 2) / all);
    }
    free(raw);
}

/* In steps: glow_new, then as often as one likes glow_looks and glow_light for what is known so far. How each site looks around: only if it is
   the one of its cell that speaks for the others too, and roughly; roughly; well. Sites are done LOT at a time, and where a whole lot looked well it
   needs not look again, so in the end it is all the same as when everything looked well at once. */
enum { FEW_ROUGH, ROUGH, WELL };
typedef struct {
    Room r;
    Tree t;
    int lots, cells, *first;                 /* first: of each cell, the site that speaks for it when only one does */
    unsigned char *asked, *looked, *well;     /* well: of each lot, whether all of it looked well */
    float *probe, *own, *direct, *reach;     /* own: what lamps give that the viewer does not draw the light of; reach: for each lot and lamp */
    Seen *seen;
} Glow;

/* direct: zeros; stays in use until glow_free. */
Glow *glow_new(const Room *given, float *direct, float *shines) {
    Glow *g = calloc(1, sizeof *g);
    Room *r = &g->r;
    *r = *given;
    g->lots = (r->sites + LOT - 1) / LOT, g->direct = direct;
    g->asked = malloc((size_t)r->sites), g->looked = calloc((size_t)r->sites, 1), g->well = calloc((size_t)g->lots, 1);
    r->cell = malloc(sizeof(int) * (size_t)r->sites);
    r->probe = g->probe = alone(r);
    g->cells = gather(r, r->cell, g->asked);
    g->first = malloc(sizeof(int) * (size_t)g->cells);
    for (int k = r->sites; k-- > 0;) g->first[r->cell[k]] = k;
    g->t = plant(r->point, 9, r->tri, r->tris);
#pragma omp parallel for schedule(dynamic, 16)
    for (int m = 0; m < r->lamps; m++) for (int q = 0; q < r->lamp[4 * m + 1]; q++) {
        int at = r->lamp[4 * m] + q;
        const float *o = r->spot + 9 * (size_t)at;
        Dice dice = {0x9E3779B97F4A7C15ull * (unsigned long long)(at + 1)};
        float from[3] = {o[0] + 0.0003f * o[3], o[1] + 0.0003f * o[4], o[2] + 0.0003f * o[5]};
        shines[at] = cast(r, &g->t, from, o + 3, 0.004f, r->drone_tri, 1, &dice).tri < 0;
    }
    g->seen = calloc((size_t)g->lots, sizeof(Seen));
    g->own = calloc((size_t)r->sites * 3 * (size_t)r->groups, sizeof(float));
    g->reach = malloc(sizeof(float) * 6 * (size_t)g->lots * (size_t)(r->lamps + 1));
    return g;
}

static void drop(Seen *s) { free(s->site), free(s->share), free(s->first), free(s->rest), free(s->pane); }

void glow_free(Glow *g) {
    for (int k = 0; k < g->lots; k++) drop(g->seen + k);
    fell(&g->t);
    free(g->seen), free(g->own), free(g->reach), free(g->asked), free(g->looked), free(g->well), free(g->first), free(g->probe), free(g->r.cell), free(g);
}

/* open_: see shades. hurry: 0 for well, 1 roughly, 2 more so. */
void glow_ground(Glow *g, int hurry, const float *field, int across, int along, unsigned char *open_) {
    Room r = g->r;
    r.rough = hurry;
    shades(&r, &g->t, field, across, along, open_);
}

/* how: of each site. again: also those of lots without anything that looks better than roughly. */
void glow_looks(Glow *g, const unsigned char *how, int again) {
    int channels = 1 + g->r.suns + g->r.groups, wide = 3 * channels;
    float *direct = g->direct, *own = g->own;
#pragma omp parallel for schedule(dynamic)
    for (int lot = 0; lot < g->lots; lot++) {
        int least = WELL, most_ = FEW_ROUGH;
        for (int k = lot * LOT; k < (lot + 1) * LOT && k < g->r.sites; k++) { if (how[k] < least) least = how[k]; if (how[k] > most_) most_ = how[k]; }
        if (g->well[lot] || (!again && most_ != WELL)) continue;
        g->well[lot] = least == WELL;
        Room mode = g->r;
        const Room *r = &mode;
        const Tree *t = &g->t;
        float (*far)[6] = (float (*)[6])(g->reach + 6 * (size_t)lot * (size_t)(r->lamps + 1));
        for (int m = 0; m < 6 * r->lamps; m++) far[m / 6][m % 6] = m % 6 < 3 ? 1e9f : -1e9f;
        unsigned int state = _mm_getcsr();
        _mm_setcsr(state | 0x8040);          /* the numbers of the nodes, read as fractions, are tiny: without this each costs a hundred steps */
        Seen *s = g->seen + lot;
        drop(s);
        s->used = 0, s->room = LOT * (most_ == FEW_ROUGH ? 4 : 24), s->site = malloc(sizeof(int) * (size_t)s->room), s->share = malloc(sizeof(float) * (size_t)s->room), s->first = malloc(sizeof(int) * (LOT + 1)), s->rest = malloc(sizeof(int) * LOT), s->pane = malloc(sizeof(int) * LOT);
        for (int k = lot * LOT, n = 0; n < LOT; n++, k++) {
            s->first[n] = s->rest[n] = s->pane[n] = s->used;
            if (k >= r->sites) continue;
            float *d = direct + (size_t)wide * k, *mine = own + 3 * (size_t)r->groups * k;
            memset(d, 0, sizeof(float) * (size_t)wide), memset(mine, 0, sizeof(float) * 3 * (size_t)r->groups);
            mode.rough = how[k] != WELL;
            g->looked[k] = how[k] != FEW_ROUGH || g->first[r->cell[k]] == k;
            if (!g->looked[k]) continue;
            Dice dice = {0x9E3779B97F4A7C15ull * (unsigned long long)(k + 1) ^ 0x5851F42D4C957F2Dull};
            const float *p = r->probe + 7 * (size_t)k, *n_ = p + 3;
            int last = k >= r->drone_site && k < r->drone_end ? r->tris : r->drone_tri;
            for (int u = 0; u < r->suns; u++) {
                const float *sun = r->sun + 4 * u;
                float way[3] = {-sun[0], -sun[1], -sun[2]}, up = dot(way, n_);
                if (up <= 0 || cast(r, t, p, way, 200, last, 1, &dice).tri >= 0) continue;
                for (int c = 0; c < 3; c++) d[1 + u + c * channels] = up / 3.14159f;
            }
            for (int m = 0; m < r->lamps; m++) {
                const int *lamp = r->lamp + 4 * m;
                const float *spot = r->spot + 9 * (size_t)lamp[0];
                float to[3] = {spot[0] - p[0], spot[1] - p[1], spot[2] - p[2]}, d2 = dot(to, to) + 1e-4f;
                float most = (spot[6] + spot[7] + spot[8]) * lamp[1] / (9.42f * d2), sure = fminf(most / 0.05f, 1);
                if (most < 0.0005f || roll(&dice) >= sure) continue;
                int many = p[6] < 0.02f || most < 0.1f || r->rough ? 1 : lamp[3] ? 2 : 5, at = (int)(roll(&dice) * lamp[1]);
                for (int q = 0; q < many; q++) {
                    const float *o = spot + 9 * ((at + q * (lamp[1] / many + 1)) % lamp[1]);
                    float way[3] = {o[0] - p[0], o[1] - p[1], o[2] - p[2]}, f2 = dot(way, way), f = sqrtf(f2);
                    float front = dot(way, n_) / f, behind = -dot(way, o + 3) / f;
                    if (front <= 0 || behind <= 0 || f < 1e-3f) continue;
                    for (int c = 0; c < 3; c++) way[c] /= f;
                    if (cast(r, t, p, way, f - 0.004f, last, 1, &dice).tri >= 0) continue;
                    float share = front * behind * lamp[1] / (3.14159f * fmaxf(f2, 0.0004f) * many * sure);
                    for (int c = 0; c < 3; c++) far[m][c] = fminf(far[m][c], p[c]), far[m][3 + c] = fmaxf(far[m][3 + c], p[c]);
                    for (int c = 0; c < 3; c++) {
                        if (lamp[3]) d[1 + r->suns + lamp[2] + c * channels] += o[6 + c] * share;
                        else mine[3 * lamp[2] + c] += o[6 + c] * share;
                    }
                }
            }
            look(r, t, k, s, &dice);
            s->pane[n] = s->used;
            if (r->flat[k] && !r->out[k])
                for (int w = 0; w < r->gates; w++) {
                    const float *o = r->gate + 12 * w;
                    float to[3] = {o[0] - p[0], o[1] - p[1], o[2] - p[2]};
                    bare(r, t, p, o, to, 4 * sqrtf(dot(o + 6, o + 6) * dot(o + 9, o + 9)), last, s, &dice);
                }
        }
        s->first[LOT] = s->used;
        _mm_setcsr(state);
    }
    /* Who did not look has the light of who did for its cell. */
#pragma omp parallel for schedule(static, 4096)
    for (int k = 0; k < g->r.sites; k++) if (!g->looked[k]) {
        int o = g->first[g->r.cell[k]];
        memcpy(direct + (size_t)wide * k, direct + (size_t)wide * o, sizeof(float) * (size_t)wide);
        memcpy(own + 3 * (size_t)g->r.groups * k, own + 3 * (size_t)g->r.groups * o, sizeof(float) * 3 * (size_t)g->r.groups);
    }
}

/* pane (sites, 3, 1 + suns): what would come straight in at the windows, see panes.py; soft has none of that where flat.
   direct, given to glow_new (sites, 3, channels): what comes straight from every sun, and of the lamps the viewer draws the light of. soft: all
   the rest. Channels: the sky, then the suns, then the lamps. reach: lowest and highest corner of what each lamp lights. hurry: as above. */
void glow_light(Glow *g, int hurry, float *soft, float *pane, float *reach) {
    Room mode = g->r;
    const Room *r = &mode;
    mode.rough = hurry;
    int lots = g->lots, cells = g->cells, channels = 1 + r->suns + r->groups, wide = 3 * channels, bounces = hurry && r->bounces > 3 ? 3 : r->bounces;
    const float *direct = g->direct, *own = g->own;
    const Seen *seen = g->seen;
    memset(pane, 0, sizeof(float) * 3 * (size_t)(1 + r->suns) * (size_t)r->sites);
    for (int m = 0; m < 6 * r->lamps; m++) reach[m] = m % 6 < 3 ? 1e9f : -1e9f;
    for (int lot = 0; lot < lots; lot++) for (int m = 0; m < r->lamps; m++) for (int c = 0; c < 3; c++) {
        const float *far = g->reach + 6 * ((size_t)lot * (size_t)(r->lamps + 1) + (size_t)m);
        reach[6 * m + c] = fminf(reach[6 * m + c], far[c]), reach[6 * m + 3 + c] = fmaxf(reach[6 * m + 3 + c], far[3 + c]);
    }
    if (hurry) for (int m = 0; m < r->lamps; m++) for (int c = 0; c < 3; c++) if (reach[6 * m + c] <= reach[6 * m + 3 + c]) reach[6 * m + c] -= CELL, reach[6 * m + 3 + c] += CELL;

    /* Every cell gives back the light that falls on it, and gets some of that of the others: a few times round among
       those asked, then once for all. */
    float *straight = calloc((size_t)wide * (size_t)cells, sizeof(float)), *send = calloc((size_t)wide * (size_t)(cells + 2), sizeof(float)), *back = calloc(3 * (size_t)cells, sizeof(float));
    float glare[r->groups];
    for (int k = 0; k < r->groups; k++) {
        glare[k] = 0;
        for (int m = 0; m < r->lamps; m++) if (r->lamp[4 * m + 2] == k) { const float *o = r->spot + 9 * (size_t)r->lamp[4 * m]; glare[k] = fmaxf(glare[k], fmaxf(o[6], fmaxf(o[7], o[8])) * r->lamp[4 * m + 1] / (4 * 3.14159f * 0.09f)); }
    }
    int *members = calloc((size_t)cells, sizeof(int)), *speak = calloc((size_t)cells, sizeof(int));
    for (int k = 0; k < r->sites; k++) members[r->cell[k]]++, speak[r->cell[k]] += g->asked[k] && g->looked[k];
    for (int k = 0; k < r->sites; k++) {
        int o = r->cell[k];
        float *to = straight + (size_t)wide * o;
        const float *d = direct + (size_t)wide * k, *b = r->back + 3 * (size_t)k, *mine = own + 3 * (size_t)r->groups * k;
        for (int c = 0; c < 3; c++) {
            back[3 * (size_t)o + c] += b[c] / members[o];
            for (int m = 1; m <= r->suns; m++) to[m + c * channels] += d[m + c * channels] * b[c] / members[o];
            /* Right at a lamp it is very bright, but so small that hardly any ray finds it: those few would show as spots. */
            for (int m = 0; m < r->groups; m++) to[1 + r->suns + m + c * channels] += fminf(d[1 + r->suns + m + c * channels] + mine[3 * m + c], glare[m]) * b[c] / members[o];
        }
        if (r->out[k])
            for (int m = 0; m < r->suns; m++) for (int c = 0; c < 3; c++) to[1 + m + c * channels] += d[1 + m + c * channels] * b[c] / members[o] * (r->sun[4 * m + 3] - 1);
    }
    for (int c = 0; c < 3; c++) {
        send[wide + c * channels] = 1, send[c * channels] = GROUND_BACK;
        for (int u = 0; u < r->suns; u++) send[1 + u + c * channels] = GROUND_BACK * fmaxf(-r->sun[4 * u + 2], 0) * r->sun[4 * u + 3] / 3.14159f;
    }
    memcpy(send + 2 * wide, straight, sizeof(float) * (size_t)wide * (size_t)cells);
    for (int pass = 1; pass <= bounces; pass++) {
        int final = pass == bounces;
#pragma omp parallel for schedule(dynamic)
        for (int lot = 0; lot < lots; lot++)
            for (int n = 0; n < LOT && lot * LOT + n < r->sites; n++) {
                int me = lot * LOT + n;
                if (!g->looked[me] || (!final && !g->asked[me])) continue;
                float sum[wide];
                memset(sum, 0, sizeof sum);
                int apart = final && r->flat[me] && !r->out[me];           /* then the light of the windows is not in it */
                for (int k = apart ? seen[lot].rest[n] : seen[lot].first[n]; k < seen[lot].pane[n]; k++) {
                    const float *l = send + (ptrdiff_t)wide * (seen[lot].site[k] + 2);
                    float share = seen[lot].share[k];
#pragma omp simd
                    for (int c = 0; c < wide; c++) sum[c] += share * l[c];
                }
                memcpy(soft + (size_t)wide * me, sum, sizeof sum);
                if (!apart) continue;
                float *to = pane + 3 * (size_t)(1 + r->suns) * me;
                for (int k = seen[lot].pane[n]; k < seen[lot].first[n + 1]; k++) {
                    const float *l = send + (ptrdiff_t)wide * (seen[lot].site[k] + 2);
                    for (int c = 0; c < 3; c++) for (int m = 0; m <= r->suns; m++) to[m + c * (1 + r->suns)] += seen[lot].share[k] * l[m + c * channels];
                }
            }
        if (final) break;
        memcpy(send + 2 * wide, straight, sizeof(float) * (size_t)wide * (size_t)cells);
        for (int k = 0; k < r->sites; k++) {
            if (!g->asked[k] || !g->looked[k]) continue;
            int o = r->cell[k];
            float *to = send + (size_t)wide * (o + 2);
            const float *b = soft + (size_t)wide * k;
            for (int c = 0; c < 3; c++)
#pragma omp simd
                for (int m = 0; m < channels; m++) to[m + c * channels] += b[m + c * channels] * back[3 * (size_t)o + c] / speak[o];
        }
    }
    float black[channels];
    for (int m = 0; m < channels; m++) black[m] = 0;
#pragma omp parallel for schedule(static, 4096)
    for (int k = 0; k < r->sites; k++) if (!g->looked[k]) {
        int o = g->first[r->cell[k]], some = 1 + r->suns;
        float *to = soft + (size_t)wide * k;
        const float *in = pane + 3 * (size_t)some * o;
        memcpy(to, soft + (size_t)wide * o, sizeof(float) * (size_t)wide);
        if (r->flat[k] && !r->out[k]) memcpy(pane + 3 * (size_t)some * k, in, sizeof(float) * 3 * (size_t)some);
        else for (int c = 0; c < 3; c++) for (int m = 0; m < some; m++) to[m + c * channels] += in[m + c * some];
    }
#pragma omp parallel for
    for (int k = 0; k < r->sites; k++)
        for (int m = 0; m < r->groups; m++) for (int c = 0; c < 3; c++) soft[(size_t)wide * k + 1 + r->suns + m + c * channels] += own[3 * ((size_t)r->groups * k + m) + c];
    for (int k = 0; k < r->sites; k += 101) for (int m = 0; m < channels; m++) black[m] += soft[(size_t)wide * k + m + channels];
    for (int m = 0; m < channels; m++) black[m] *= 101e-3f / r->sites;            /* a thousandth of what is usual */
    free(send), free(straight), free(back), free(members), free(speak);
    even(r, soft, channels, black);
    float none[1 + r->suns];
    for (int m = 0; m <= r->suns; m++) none[m] = 0;
    even(r, pane, 1 + r->suns, none);
}

/* All of it at once, well or roughly. shines: of every spot, whether it is free to: not if it is set into something. The last four: see shades. */
void glow(Room *r, float *direct, float *soft, float *pane, float *reach, float *shines, const float *field, int across, int along, unsigned char *open_) {
    Glow *g = glow_new(r, direct, shines);
    unsigned char *how = malloc((size_t)r->sites + 1);
    memset(how, r->rough ? ROUGH : WELL, (size_t)r->sites);
    glow_ground(g, r->rough, field, across, along, open_);
    glow_looks(g, how, 1);
    glow_light(g, r->rough, soft, pane, reach);
    free(how), glow_free(g);
}

/* What is seen from a place, along each of these ways: a site, or -1 for the sky, -2 for the land far away. */
static void sees_(const Room *r, const Tree *tree, const float *from, const float *way, int many, int *site) {
#pragma omp parallel for schedule(dynamic, 64)
    for (int k = 0; k < many; k++) {
        Dice dice = {0x9E3779B97F4A7C15ull * (unsigned long long)(k + 1)};
        Hit h = cast(r, tree, from, way + 3 * k, 200, r->drone_tri, 0, &dice);
        site[k] = h.tri < 0 ? (way[3 * k + 2] > 0 ? SKY : FAR_GROUND) : r->site_of[r->tri[3 * (size_t)h.tri]];
    }
}
void meets(const Room *r, const float *from, const float *way, int many, int *site) {
    Tree t = plant(r->point, 9, r->tri, r->drone_tri);
    sees_(r, &t, from, way, many, site);
    fell(&t);
}
void glow_meets(const Glow *g, const float *from, const float *way, int many, int *site) { sees_(&g->r, &g->t, from, way, many, site); }

enum { FEW = 20, ALL = 112, STEP = 4 };
/* How much of the light of the windows reaches one dot of a flat surface of panes.py, 0 to 255. b: 16 numbers about it. Every dot
   looks at the same spots of a window (at), evenly spread, so there is no grain. */
static float reaches(const Room *r, const Tree *t, const float *b, int x, int y, const float (*at)[2]) {
    const float *n = b + 9;
    /* A little in from the edges, where something else begins. */
    float sideA = sqrtf(dot(b + 3, b + 3)), sideB = sqrtf(dot(b + 6, b + 6)), inA = fminf(0.003f / sideA, 0.4f), inB = fminf(0.003f / sideB, 0.4f);
    float u = fminf(fmaxf((float)x / (b[14] - 1), inA), 1 - inA), v = fminf(fmaxf((float)y / (b[15] - 1), inB), 1 - inB), p[3], open_ = 0, all = 0;
    Dice dice = {0x9E3779B97F4A7C15ull * (unsigned long long)(b[13] + y + 1) ^ 0x5851F42D4C957F2Dull * (unsigned long long)(b[12] + x + 1)};
    for (int c = 0; c < 3; c++) p[c] = b[c] + u * b[3 + c] + v * b[6 + c] + 0.0007f * n[c];
    for (int g = 0; g < r->gates; g++) {
        const float *o = r->gate + 12 * g;
        float to_[3] = {o[0] - p[0], o[1] - p[1], o[2] - p[2]}, d2 = dot(to_, to_), size = sqrtf(dot(o + 6, o + 6) * dot(o + 9, o + 9));
        if (dot(to_, o + 3) > 0.02f || dot(to_, n) < -2 * sqrtf(dot(o + 6, o + 6) + dot(o + 9, o + 9)) || size / d2 < 0.004f) continue;
        float free_ = 0, there = 0;
        int seen = 0, tried = 0;
        for (int m = 0; m < ALL; m++) {
            float way[3];
            for (int c = 0; c < 3; c++) way[c] = to_[c] + at[m][0] * o[6 + c] + at[m][1] * o[9 + c];
            float f2 = dot(way, way), f = sqrtf(f2);
            for (int c = 0; c < 3; c++) way[c] /= f;
            float front = dot(way, n), behind = -dot(way, o + 3);
            if (front <= 0 || behind <= 0.01f) continue;
            float much = front * behind * size / fmaxf(f2, 0.02f) * (way[2] > 0 ? 1 : 0.35f);       /* the ground gives less than the sky */
            there += much, tried++;
            /* Up to just before the window: its thin bars take a little everywhere, and only the sun draws them. */
            if (cast(r, t, p, way, fmaxf(f - BEFORE(behind), 0.01f), r->drone_tri, 1, &dice).tri < 0) free_ += much, seen++;
            if (tried == FEW && (seen == 0 || seen == FEW || r->rough)) break;
        }
        if (tried) {
            float part = 0;                                       /* how much this window gives there in all: by all its spots */
            for (int m = 0; m < 9; m++) {
                float way[3];
                for (int c = 0; c < 3; c++) way[c] = to_[c] + (m % 3 - 1) * 0.67f * o[6 + c] + (m / 3 - 1) * 0.67f * o[9 + c];
                float f2 = dot(way, way), f = sqrtf(f2);
                part += fmaxf(dot(way, n), 0) * fmaxf(-dot(way, o + 3), 0) / f2 * size / fmaxf(f2, 0.02f) * (way[2] > 0 ? 1 : 0.35f) / 9;
                (void)f;
            }
            part *= fminf((size / d2 - 0.004f) / 0.008f, 1);     /* one far away fades out, so there is no line where it ends */
            all += part, open_ += part * free_ / there;
        }
    }
    return all > 0 ? 255 * open_ / all : 0;
}

/* The same for all dots of all surfaces. First every fourth dot is worked out, each way. Where those and one in their middle agree,
   the ones between follow from them: that is most of a room, as such light changes slowly. Where they do not, at the foot of a
   shadow, every dot is worked out. box: 16 numbers for each surface. */
static void shaded(const Room *r, const Tree *tree, const float *box, int many, int wide, unsigned char *out) {
    float at[ALL][2];
    for (int m = 0; m < ALL; m++) {
        float a = 0.7548777f * (m + 1), b = 0.5698403f * (m + 1);
        at[m][0] = 2 * (a - floorf(a)) - 1, at[m][1] = 2 * (b - floorf(b)) - 1;
    }
    int lines = 0, *first = malloc(sizeof(int) * ((size_t)many + 1));
#define KNOTS(n) (((n) - 2) / STEP + 2)                 /* every fourth, and the last */
#define KNOT(k, n) ((k) * STEP < (n) - 1 ? (k) * STEP : (n) - 1)
    for (int k = 0; k < many; k++) first[k] = lines, lines += KNOTS((int)box[16 * k + 15]);
    first[many] = lines;
    int *whose = malloc(sizeof(int) * (size_t)lines + 4);
    for (int k = 0; k < many; k++) for (int y = first[k]; y < first[k + 1]; y++) whose[y] = k;
    int across = KNOTS(wide) + 1;
    float *done = malloc(sizeof(float) * (size_t)across * (size_t)lines + 4);
#pragma omp parallel for schedule(dynamic, 4)
    for (int line = 0; line < lines; line++) {
        unsigned int mode = _mm_getcsr();
        _mm_setcsr(mode | 0x8040);
        const float *b = box + 16 * (size_t)whose[line];
        int columns = (int)b[14], y = KNOT(line - first[whose[line]], (int)b[15]);
        for (int k = 0; k < KNOTS(columns); k++) done[(size_t)across * line + k] = reaches(r, tree, b, KNOT(k, columns), y, at);
        _mm_setcsr(mode);
    }
#pragma omp parallel for schedule(dynamic, 4)
    for (int line = 0; line < lines; line++) {
        if (line + 1 == first[whose[line] + 1]) continue;
        unsigned int mode = _mm_getcsr();
        _mm_setcsr(mode | 0x8040);
        const float *b = box + 16 * (size_t)whose[line];
        int columns = (int)b[14], rows = (int)b[15], k = line - first[whose[line]], y0 = KNOT(k, rows), y1 = KNOT(k + 1, rows);
        unsigned char *to = out + (size_t)b[13] * (size_t)wide + (size_t)b[12];
        for (int c = 0; c + 1 < KNOTS(columns); c++) {
            int x0 = KNOT(c, columns), x1 = KNOT(c + 1, columns), endX = x1 == columns - 1 ? x1 : x1 - 1, endY = y1 == rows - 1 ? y1 : y1 - 1, xm = (x0 + x1) / 2, ym = (y0 + y1) / 2;
            const float *l = done + (size_t)across * line + c, *h = l + across, v[4] = {l[0], l[1], h[0], h[1]};
            float least = fminf(fminf(v[0], v[1]), fminf(v[2], v[3])), most = fmaxf(fmaxf(v[0], v[1]), fmaxf(v[2], v[3]));
#define BETWEEN(x, y) ({ float a_ = (float)((x) - x0) / (x1 - x0), b_ = (float)((y) - y0) / (y1 - y0); (v[0] * (1 - a_) + v[1] * a_) * (1 - b_) + (v[2] * (1 - a_) + v[3] * a_) * b_; })
            int calm = most - least < 24;
            if (r->rough) calm = 1;
            else if (calm) calm = fabsf(reaches(r, tree, b, xm, ym, at) - BETWEEN(xm, ym)) < 3;
            for (int y = y0; y <= endY; y++) for (int x = x0; x <= endX; x++) {
                int knot = (x == x0 || x == x1) && (y == y0 || y == y1);
                to[(size_t)wide * y + x] = (unsigned char)((calm || knot ? BETWEEN(x, y) : reaches(r, tree, b, x, y, at)) + 0.5f);
            }
        }
        _mm_setcsr(mode);
    }
    free(first), free(whose), free(done);
}
void shade(const Room *r, const float *box, int many, int wide, unsigned char *out) {
    Tree t = plant(r->point, 9, r->tri, r->drone_tri);
    shaded(r, &t, box, many, wide, out);
    fell(&t);
}
void glow_shade(const Glow *g, int hurry, const float *box, int many, int wide, unsigned char *out) {
    Room r = g->r;
    r.rough = hurry;
    shaded(&r, &g->t, box, many, wide, out);
}

/* The light as the viewer reads it: 4 bytes for each three numbers, which share how large they are. One layer for each
   channel of soft, then one for each kind of lamp of direct, then those of pane. */
void pack(const Room *r, const float *direct, const float *soft, const float *pane, unsigned char *out, long layer) {
    int channels = 1 + r->suns + r->groups, lamps = r->groups - 1;        /* the last are never the viewer's */
#pragma omp parallel for schedule(static)
    for (int m = 0; m < channels + lamps + 1 + r->suns; m++) {
        int panes = m >= channels + lamps, step = panes ? 1 + r->suns : channels;
        const float *from = panes ? pane + (m - channels - lamps) : m < channels ? soft + m : direct + (m - channels) + 1 + r->suns;
        unsigned char *to = out + layer * m;
        for (int k = 0; k < r->sites; k++, from += 3 * step, to += 4) {
            float a = from[0], b = from[step], c = from[2 * step], most = fmaxf(a, fmaxf(b, c));
            if (!(most > 1e-9f)) { to[0] = to[1] = to[2] = to[3] = 0; continue; }
            int e;
            float scale = frexpf(fminf(most, 1e6f), &e) * 255.99f / most;
            to[0] = (unsigned char)(fmaxf(a, 0) * scale), to[1] = (unsigned char)(fmaxf(b, 0) * scale), to[2] = (unsigned char)(fmaxf(c, 0) * scale), to[3] = (unsigned char)(e + 128);
        }
    }
}
