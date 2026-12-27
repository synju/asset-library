/* The fast half of plan.py: fitting things into a room, and feeling what is in it.

   A shape is a triangle mesh with a tree of boxes over it. A room is a list of pieces,
   each a shape with its own place and stretch. Nothing is rounded off: lasers and touching
   work on the triangles themselves. Metres, z up. Matrices are 3 rows of 4. */

#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

typedef struct { float lo[3]; int first; float hi[3]; int count; } Node;   /* count 0: children at first, first + 1 */
typedef struct {
    const float *tri; const Node *node;
    double lo[3], hi[3], foot[4];
    const double *level; int levels;                                      /* flat tops, 7 numbers each: see about in pack.py */
} Shape;
typedef struct { int shape; double m[12], w[12], lo[3], hi[3]; } Piece;    /* m: into the room, w: back */
typedef struct { double lo[3], hi[3]; int piece; } Taken;                  /* piece -1: just keep clear */
enum { WALLS = 48, SOLIDS = 96, INSIDES = 16 };
#define CELL 0.1                                                          /* of the grid for walkways */
typedef struct {
    double x, y, turn, length;                                            /* its middle, the way it faces, see on_wall */
    double sticks, flat_above, least_wide;                                /* see plan.py */
} Wall;
typedef struct {
    Piece *piece; int pieces, piece_room;
    Taken *taken; int takens, taken_room;
    uint64_t dice;
    double wide, deep, high, under;
    int joists;                                                           /* ceiling with 4 or 5: only fix things to these */
    Wall side[WALLS]; int walls;
    double solid[SOLIDS][6]; int solids;                                  /* inside of walls and corners outside: nothing can be there */
    double area[4];                                                       /* the part of it things are put in now: x and y, low and high */
    double yard[4], inside[INSIDES][4]; int insides;                      /* the plot, and what of it is in the building: x and y, low and high */
    unsigned char *way; int way_room, across, down;                       /* floor cells that stay free to walk */
    int wall; double along;                                               /* of the last thing put on a wall */
} Room;

static Shape *shapes; static int shape_count, shape_room;

/* ---- small sums -------------------------------------------------------------- */

static double dot(const double *a, const double *b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
static void cross(const double *a, const double *b, double *o) {
    double x = a[1] * b[2] - a[2] * b[1], y = a[2] * b[0] - a[0] * b[2], z = a[0] * b[1] - a[1] * b[0];
    o[0] = x; o[1] = y; o[2] = z;
}
static void sub(const double *a, const double *b, double *o) { for (int i = 0; i < 3; i++) o[i] = a[i] - b[i]; }
static void copy(const double *a, double *o) { memcpy(o, a, 3 * sizeof(double)); }
static void point(const double *m, const double *p, double *o) {
    for (int i = 0; i < 3; i++) o[i] = m[4 * i] * p[0] + m[4 * i + 1] * p[1] + m[4 * i + 2] * p[2] + m[4 * i + 3];
}
static void arrow(const double *m, const double *p, double *o) {
    for (int i = 0; i < 3; i++) o[i] = m[4 * i] * p[0] + m[4 * i + 1] * p[1] + m[4 * i + 2] * p[2];
}
static void times(const double *a, const double *b, double *o) {
    double t[12];
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 4; j++)
            t[4 * i + j] = a[4 * i] * b[j] + a[4 * i + 1] * b[4 + j] + a[4 * i + 2] * b[8 + j] + (j == 3 ? a[4 * i + 3] : 0);
    memcpy(o, t, sizeof t);
}
static void inverse(const double *m, double *o) {
    double a[3] = {m[0], m[4], m[8]}, b[3] = {m[1], m[5], m[9]}, c[3] = {m[2], m[6], m[10]}, t[3] = {m[3], m[7], m[11]}, r[3][3];
    cross(b, c, r[0]); cross(c, a, r[1]); cross(a, b, r[2]);
    double d = dot(a, r[0]);
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) o[4 * i + j] = r[i][j] / d;
        o[4 * i + 3] = -dot(r[i], t) / d;
    }
}
/* The upright box around a box that is moved by m. */
static void around(const double *m, const double *lo, const double *hi, double *low, double *high) {
    double mid[3], c[3];
    for (int i = 0; i < 3; i++) mid[i] = (lo[i] + hi[i]) / 2;
    point(m, mid, c);
    for (int i = 0; i < 3; i++) {
        double h = 0;
        for (int j = 0; j < 3; j++) h += fabs(m[4 * i + j]) * (hi[j] - lo[j]) / 2;
        low[i] = c[i] - h; high[i] = c[i] + h;
    }
}
static void placed(double x, double y, double z, double degrees, double *m) {
    double a = degrees * M_PI / 180, c = cos(a), s = sin(a);
    double t[12] = {c, -s, 0, x, s, c, 0, y, 0, 0, 1, z};
    memcpy(m, t, sizeof t);
}

/* ---- dice ---------------------------------------------------------------------- */

static uint64_t roll(Room *r) {
    uint64_t z = (r->dice += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}
static double unit(Room *r) { return (double)(roll(r) >> 11) / 9007199254740992.0; }
static double between(Room *r, double a, double b) { return a + (b - a) * unit(r); }
static double bell(Room *r) { return sqrt(-2 * log(1 - unit(r))) * cos(2 * M_PI * unit(r)); }

/* ---- shapes ---------------------------------------------------------------------- */

static const float *sort_tri; static int sort_axis;
static float middle_of(int t) { const float *p = sort_tri + 9 * t + sort_axis; return p[0] + p[3] + p[6]; }

/* Puts the triangle that belongs at k there, smaller ones before it, larger after. */
static void split(int *order, int low, int high, int k) {
    while (low < high) {
        float pivot = middle_of(order[(low + high) / 2]);
        int i = low, j = high;
        while (i <= j) {
            while (middle_of(order[i]) < pivot) i++;
            while (middle_of(order[j]) > pivot) j--;
            if (i <= j) { int t = order[i]; order[i++] = order[j]; order[j--] = t; }
        }
        if (k <= j) high = j; else if (k >= i) low = i; else return;
    }
}

static void grow(const float *tri, int *order, int first, int count, Node *node, int me, int *used) {
    Node *n = node + me;
    float lo[3] = {1e30f, 1e30f, 1e30f}, hi[3] = {-1e30f, -1e30f, -1e30f}, a[3] = {1e30f, 1e30f, 1e30f}, b[3] = {-1e30f, -1e30f, -1e30f};
    for (int k = first; k < first + count; k++) {
        const float *p = tri + 9 * order[k];
        for (int i = 0; i < 3; i++) {
            for (int c = 0; c < 3; c++) { lo[i] = fminf(lo[i], p[3 * c + i]); hi[i] = fmaxf(hi[i], p[3 * c + i]); }
            float mid = p[i] + p[3 + i] + p[6 + i];
            a[i] = fminf(a[i], mid); b[i] = fmaxf(b[i], mid);
        }
    }
    memcpy(n->lo, lo, sizeof lo); memcpy(n->hi, hi, sizeof hi);
    int axis = 0;
    for (int i = 1; i < 3; i++) if (b[i] - a[i] > b[axis] - a[axis]) axis = i;
    if (count <= 4) { n->first = first; n->count = count; return; }
    sort_tri = tri; sort_axis = axis;
    int half = count / 2;
    split(order, first, first + count - 1, first + half);
    int child = *used; *used += 2;
    n->first = child; n->count = 0;
    grow(tri, order, first, half, node, child, used);
    grow(tri, order, first + half, count - half, node, child + 1, used);
}

/* Works out the tree of a mesh, once, when it is saved. order: how to sort the triangles.
   node needs room for 2 * count. Returns how many were used. */
int tree(const float *tri, int count, int *order, Node *node) {
    int used = 1;
    for (int k = 0; k < count; k++) order[k] = k;
    grow(tri, order, 0, count, node, 0, &used);
    return used;
}

/* The arrays stay the caller's and must stay where they are. */
int add_shape(const float *tri, const Node *node, const double *lo, const double *hi, const double *foot, const double *level, int levels) {
    if (shape_count == shape_room) shapes = realloc(shapes, (shape_room = shape_room ? 2 * shape_room : 256) * sizeof(Shape));
    Shape *s = shapes + shape_count;
    s->tri = tri; s->node = node; s->level = level; s->levels = levels;
    copy(lo, s->lo); copy(hi, s->hi); memcpy(s->foot, foot, 4 * sizeof(double));
    return shape_count++;
}

/* ---- feeling a mesh ---------------------------------------------------------------- */

/* Whether a ray gets into a box before limit, and where. Plain comparisons, as fmin and fmax are calls. */
static inline int enters(const float *lo, const float *hi, const double *from, const double *over, double limit, double *where) {
    double a = 0, b = limit;
    for (int i = 0; i < 3; i++) {
        double t = (lo[i] - from[i]) * over[i], u = (hi[i] - from[i]) * over[i];
        double in = t < u ? t : u, out = t < u ? u : t;
        a = in > a ? in : a; b = out < b ? out : b;
    }
    *where = a;
    return a <= b * (1 + 1e-9) + 1e-9;
}

/* Distance along the ray to the nearest triangle, or limit. The ray need not have length 1.
   The nearer half of the tree goes first, so most of the other is never looked at. */
static double ray_shape(const Shape *s, const double *from, const double *way, double limit) {
    struct { int node; double where; } stack[64];
    int top = 0;
    double over[3], where;
    for (int i = 0; i < 3; i++) over[i] = 1 / (fabs(way[i]) > 1e-12 ? way[i] : copysign(1e-12, way[i]));
    if (!enters(s->node->lo, s->node->hi, from, over, limit, &where)) return limit;
    stack[top].node = 0; stack[top++].where = where;
    while (top) {
        top--;
        if (stack[top].where > limit * (1 + 1e-9) + 1e-9) continue;
        const Node *n = s->node + stack[top].node;
        if (!n->count) {
            const Node *c = s->node + n->first;
            double a, b;
            int left = enters(c[0].lo, c[0].hi, from, over, limit, &a), right = enters(c[1].lo, c[1].hi, from, over, limit, &b);
            if (left && right) {
                int first = b < a;                                        /* the nearer one, on top of the pile */
                stack[top].node = n->first + !first; stack[top++].where = first ? a : b;
                stack[top].node = n->first + first; stack[top++].where = first ? b : a;
            } else if (left) { stack[top].node = n->first; stack[top++].where = a; }
            else if (right) { stack[top].node = n->first + 1; stack[top++].where = b; }
            continue;
        }
        for (int k = n->first; k < n->first + n->count; k++) {
            const float *p = s->tri + 9 * k;
            double e[3], f[3], g[3], h[3], q[3];
            for (int i = 0; i < 3; i++) { e[i] = (double)p[3 + i] - p[i]; f[i] = (double)p[6 + i] - p[i]; g[i] = from[i] - p[i]; }
            cross(way, f, h);
            double d = dot(e, h);
            if (d == 0) continue;
            double u = dot(g, h) / d;
            if (u < 0 || u > 1) continue;
            cross(g, e, q);
            double v = dot(way, q) / d;
            if (v < 0 || u + v > 1) continue;
            double t = dot(f, q) / d;
            if (t >= 0 && t < limit) limit = t;
        }
    }
    return limit;
}

/* Does a triangle reach into the box from -half to half? (separating axes) */
static int triangle_in_box(double v[3][3], const double *half) {
    for (int i = 0; i < 3; i++) {
        double a = fmin(v[0][i], fmin(v[1][i], v[2][i])), b = fmax(v[0][i], fmax(v[1][i], v[2][i]));
        if (a > half[i] || b < -half[i]) return 0;
    }
    double e[3][3], n[3];
    for (int k = 0; k < 3; k++) sub(v[(k + 1) % 3], v[k], e[k]);
    cross(e[0], e[1], n);
    if (fabs(dot(n, v[0])) > half[0] * fabs(n[0]) + half[1] * fabs(n[1]) + half[2] * fabs(n[2])) return 0;
    for (int k = 0; k < 3; k++)
        for (int i = 0; i < 3; i++) {
            double axis[3] = {0, 0, 0}, c[3];
            axis[i] = 1;
            cross(axis, e[k], c);
            double p = dot(c, v[0]), q = dot(c, v[1]), s = dot(c, v[2]);
            double reach = half[0] * fabs(c[0]) + half[1] * fabs(c[1]) + half[2] * fabs(c[2]);
            if (fmin(p, fmin(q, s)) > reach || fmax(p, fmax(q, s)) < -reach) return 0;
        }
    return 1;
}

/* Does the shape reach into a box? turn: the box's own place in the shape's space. */
static int box_in_shape(const Shape *s, const double *turn, const double *lo, const double *hi) {
    double back[12], low[3], high[3], mid[3], half[3];
    inverse(turn, back);
    around(turn, lo, hi, low, high);
    for (int i = 0; i < 3; i++) { mid[i] = (lo[i] + hi[i]) / 2; half[i] = (hi[i] - lo[i]) / 2; }
    int stack[64], top = 0;
    stack[top++] = 0;
    while (top) {
        const Node *n = s->node + stack[--top];
        int apart = 0;
        for (int i = 0; i < 3; i++) apart |= n->lo[i] > high[i] || n->hi[i] < low[i];
        if (apart) continue;
        if (!n->count) { stack[top++] = n->first; stack[top++] = n->first + 1; continue; }
        for (int k = n->first; k < n->first + n->count; k++) {
            double v[3][3];
            for (int c = 0; c < 3; c++) {
                double p[3] = {s->tri[9 * k + 3 * c], s->tri[9 * k + 3 * c + 1], s->tri[9 * k + 3 * c + 2]};
                point(back, p, v[c]);
                sub(v[c], mid, v[c]);
            }
            if (triangle_in_box(v, half)) return 1;
        }
    }
    return 0;
}

/* Squared distance from the origin to a triangle. */
static double triangle_distance(double v[3][3]) {
    double ab[3], ac[3], ap[3], bp[3], cp[3], spot[3];
    sub(v[1], v[0], ab); sub(v[2], v[0], ac);
    for (int i = 0; i < 3; i++) { ap[i] = -v[0][i]; bp[i] = -v[1][i]; cp[i] = -v[2][i]; }
    double d1 = dot(ab, ap), d2 = dot(ac, ap), d3 = dot(ab, bp), d4 = dot(ac, bp), d5 = dot(ab, cp), d6 = dot(ac, cp);
    double vc = d1 * d4 - d3 * d2, vb = d5 * d2 - d1 * d6, va = d3 * d6 - d5 * d4, t = 0, u = 0;
    if (d1 <= 0 && d2 <= 0) { t = u = 0; }
    else if (d3 >= 0 && d4 <= d3) { t = 1; }
    else if (d6 >= 0 && d5 <= d6) { u = 1; }
    else if (vc <= 0 && d1 >= 0 && d3 <= 0) { t = d1 / (d1 - d3); }
    else if (vb <= 0 && d2 >= 0 && d6 <= 0) { u = d2 / (d2 - d6); }
    else if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { u = (d4 - d3) / (d4 - d3 + d5 - d6); t = 1 - u; }
    else { double all = va + vb + vc; if (all > 0) { t = vb / all; u = vc / all; } }
    for (int i = 0; i < 3; i++) spot[i] = v[0][i] + t * ab[i] + u * ac[i];
    return dot(spot, spot);
}

/* ---- rooms ---------------------------------------------------------------------------- */

Room *new_room(void) { return calloc(1, sizeof(Room)); }
void free_room(Room *r) { free(r->piece); free(r->taken); free(r->way); free(r); }
void empty_room(Room *r, uint64_t seed) { r->pieces = r->takens = r->walls = r->solids = r->insides = r->across = r->down = 0; r->dice = seed; }

void set_room(Room *r, double wide, double deep, double high, double under, int joists) {
    r->wide = wide; r->deep = deep; r->high = high; r->under = under; r->joists = joists;
    r->area[0] = -wide / 2; r->area[1] = -deep / 2; r->area[2] = wide / 2; r->area[3] = deep / 2;
}
/* row: x, y, turn, length, sticks, flat_above, least_wide. */
int add_wall(Room *r, const double *row) {
    if (r->walls == WALLS) return -1;
    memcpy(r->side + r->walls, row, sizeof(Wall));
    return r->walls++;
}
int add_solid(Room *r, const double *box) {
    if (r->solids == SOLIDS) return -1;
    memcpy(r->solid[r->solids], box, 6 * sizeof(double));
    return r->solids++;
}
/* From now on one can also fly outside. Returns 0 when it does not fit. */
int set_yard(Room *r, const double *yard, const double *inside, int count) {
    if (count > INSIDES) return 0;
    memcpy(r->yard, yard, sizeof r->yard);
    memcpy(r->inside, inside, count * sizeof r->inside[0]);
    r->insides = count;
    return 1;
}
static int in_building(const Room *r, const double *p) {
    for (int n = 0; n < r->insides; n++) if (p[0] > r->inside[n][0] && p[1] > r->inside[n][1] && p[0] < r->inside[n][2] && p[1] < r->inside[n][3]) return 1;
    return !r->insides;                                                   /* no yard: all there is */
}
void set_area(Room *r, const double *area) { memcpy(r->area, area, sizeof r->area); }

/* Is any of a box inside a wall, or outside? slack: how far in still counts as touching. */
static int in_solid(const Room *r, const double *lo, const double *hi, double slack) {
    for (int n = 0; n < r->solids; n++) {
        const double *s = r->solid[n];
        if (lo[0] < s[3] - slack && hi[0] > s[0] + slack && lo[1] < s[4] - slack && hi[1] > s[1] + slack && lo[2] < s[5] - slack && hi[2] > s[2] + slack) return 1;
    }
    return 0;
}

static void take(Room *r, const double *lo, const double *hi, int piece) {
    if (r->takens == r->taken_room) r->taken = realloc(r->taken, (r->taken_room = r->taken_room ? 2 * r->taken_room : 256) * sizeof(Taken));
    Taken *t = r->taken + r->takens++;
    copy(lo, t->lo); copy(hi, t->hi); t->piece = piece;
}

int put(Room *r, int shape, const double *m, int taken) {
    if (r->pieces == r->piece_room) r->piece = realloc(r->piece, (r->piece_room = r->piece_room ? 2 * r->piece_room : 512) * sizeof(Piece));
    Piece *p = r->piece + r->pieces;
    p->shape = shape;
    memcpy(p->m, m, sizeof p->m);
    inverse(m, p->w);
    around(m, shapes[shape].lo, shapes[shape].hi, p->lo, p->hi);
    if (taken) take(r, p->lo, p->hi, r->pieces);
    return r->pieces++;
}

/* A place on wall k. x runs along it from its middle. Its turn is 0 for one at the back, whose
   face looks to -y, -90 at the right, 180 in front, 90 at the left. */
void on_wall(const Room *r, int k, double x, double z, double out, double *m) {
    const Wall *w = r->side + k;
    double a = w->turn * M_PI / 180, c = cos(a), s = sin(a);
    placed(w->x + s * out + c * x, w->y - c * out + s * x, z, w->turn, m);
}

/* Is a spot within reach of the inside of a wall, or outside? */
int in_wall(const Room *r, const double *spot, double reach) {
    double lo[3] = {spot[0] - reach, spot[1] - reach, spot[2]}, hi[3] = {spot[0] + reach, spot[1] + reach, spot[2]};
    return in_solid(r, lo, hi, 0);
}

/* Many boxes and rods at once, for walls, floors and ceilings. row: middle, turn in degrees
   about x, y and z, size, shape number. base: where all of them go together. */
void put_many(Room *r, const double *base, const double *row, int count) {
    for (int k = 0; k < count; k++, row += 10) {
        double a = row[3] * M_PI / 180, b = row[4] * M_PI / 180, c = row[5] * M_PI / 180;
        double ca = cos(a), sa = sin(a), cb = cos(b), sb = sin(b), cc = cos(c), sc = sin(c);
        double m[12] = {
            cc * cb * row[6], (cc * sb * sa - sc * ca) * row[7], (cc * sb * ca + sc * sa) * row[8], row[0],
            sc * cb * row[6], (sc * sb * sa + cc * ca) * row[7], (sc * sb * ca - cc * sa) * row[8], row[1],
            -sb * row[6], cb * sa * row[7], cb * ca * row[8], row[2]};
        times(base, m, m);
        put(r, (int)row[9], m, 0);
    }
}

void keep_clear(Room *r, int k, double x, double z, double wide, double tall, double out) {
    double m[12], a[3] = {-wide / 2, -out, 0}, b[3] = {wide / 2, 0.05, tall}, lo[3], hi[3];
    on_wall(r, k, x, z, 0, m);
    around(m, a, b, lo, hi);
    take(r, lo, hi, -1);
}

static int is_free(const Room *r, const double *lo, const double *hi, int but, double gap) {
    for (int n = 0; n < r->takens; n++) {
        const Taken *t = r->taken + n;
        if (t->piece >= 0 && t->piece == but) continue;
        if (lo[0] < t->hi[0] + gap && hi[0] > t->lo[0] - gap && lo[1] < t->hi[1] + gap && hi[1] > t->lo[1] - gap
            && lo[2] < t->hi[2] + gap && hi[2] > t->lo[2] - gap) return 0;
    }
    return 1;
}
static int inside(const Room *r, const double *lo, const double *hi) {
    return lo[0] > -r->wide / 2 && hi[0] < r->wide / 2 && lo[1] > -r->deep / 2 && hi[1] < r->deep / 2 && hi[2] < r->high
        && !in_solid(r, lo, hi, 0.001);
}
static int one_of(Room *r, uint64_t walls) {
    int k;
    if (r->walls < 64) walls &= (1ULL << r->walls) - 1;
    if (!walls) return -1;
    do k = roll(r) % r->walls; while (!(walls >> k & 1));
    return k;
}

/* ---- walkways ------------------------------------------------------------------------- */

static int in_way(const Room *r, const double *lo, const double *hi) {
    if (!r->across || lo[2] > 1.7) return 0;
    int a = fmax(0, floor((lo[0] + r->wide / 2) / CELL)), b = fmin(r->across - 1, floor((hi[0] + r->wide / 2) / CELL));
    int c = fmax(0, floor((lo[1] + r->deep / 2) / CELL)), d = fmin(r->down - 1, floor((hi[1] + r->deep / 2) / CELL));
    for (int y = c; y <= d; y++) for (int x = a; x <= b; x++) if (r->way[y * r->across + x]) return 1;
    return 0;
}

/* Can someone half this wide walk from a spot to each of the goals (x and y)? Returns how many
   they cannot get to. mark: from now on careful things stay out of the way there. */
int walk(Room *r, const double *from, const double *goal, int goals, double half, int mark) {
    int nx = ceil(r->wide / CELL), ny = ceil(r->deep / CELL), all = nx * ny, missed = 0;
    unsigned char *shut = calloc(all, 1);
    int *back = malloc(all * sizeof(int)), *queue = malloc(all * sizeof(int));
    for (int n = -1; n < r->takens + r->solids; n++) {
        const double *lo, *hi;
        double edge[2][3] = {{-r->wide / 2, -r->deep / 2}, {r->wide / 2, r->deep / 2}};
        if (n < 0) {                                                      /* the outer walls */
            for (int y = 0; y < ny; y++) for (int x = 0; x < nx; x++) {
                double px = edge[0][0] + (x + 0.5) * CELL, py = edge[0][1] + (y + 0.5) * CELL;
                if (px < edge[0][0] + half || px > edge[1][0] - half || py < edge[0][1] + half || py > edge[1][1] - half) shut[y * nx + x] = 1;
            }
            continue;
        }
        if (n < r->takens) { if (r->taken[n].piece < 0) continue; lo = r->taken[n].lo; hi = r->taken[n].hi; }
        else { lo = r->solid[n - r->takens]; hi = lo + 3; }
        if (lo[2] > 1.7 || hi[2] < 0.04) continue;
        int a = fmax(0, ceil((lo[0] - half - edge[0][0]) / CELL - 0.5)), b = fmin(nx - 1, floor((hi[0] + half - edge[0][0]) / CELL - 0.5));
        int c = fmax(0, ceil((lo[1] - half - edge[0][1]) / CELL - 0.5)), d = fmin(ny - 1, floor((hi[1] + half - edge[0][1]) / CELL - 0.5));
        for (int y = c; y <= d; y++) for (int x = a; x <= b; x++) shut[y * nx + x] = 1;
    }
    for (int k = 0; k < all; k++) back[k] = -1;
    int first = 0, last = 0;
#define NEAREST(p, ok, out) do { double best_ = 0.45 * 0.45; out = -1; \
        for (int k_ = 0; k_ < all; k_++) if (ok) { \
            double dx_ = (k_ % nx + 0.5) * CELL - r->wide / 2 - (p)[0], dy_ = (k_ / nx + 0.5) * CELL - r->deep / 2 - (p)[1], g_ = dx_ * dx_ + dy_ * dy_; \
            if (g_ < best_) { best_ = g_; out = k_; } } } while (0)
    int start;
    NEAREST(from, !shut[k_], start);
    if (start >= 0) { back[start] = start; queue[last++] = start; }
    while (first < last) {
        int k = queue[first++], x = k % nx, y = k / nx;
        static const int go[8][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}, {1, 1}, {1, -1}, {-1, 1}, {-1, -1}};
        for (int n = 0; n < 8; n++) {
            int u = x + go[n][0], v = y + go[n][1];
            if (u < 0 || v < 0 || u >= nx || v >= ny || shut[v * nx + u] || back[v * nx + u] >= 0) continue;
            if (n > 3 && (shut[y * nx + u] || shut[v * nx + x])) continue;
            back[v * nx + u] = k; queue[last++] = v * nx + u;
        }
    }
    if (mark) {
        if (r->way_room < all) r->way = realloc(r->way, r->way_room = all);
        memset(r->way, 0, all);
        r->across = nx; r->down = ny;
    }
    for (int n = 0; n < goals; n++) {
        int k;
        NEAREST(goal + 2 * n, back[k_] >= 0, k);
        if (k < 0) { missed++; continue; }
        for (int reach = half / CELL; mark; k = back[k]) {
            int x = k % nx, y = k / nx;
            for (int v = y - reach; v <= y + reach; v++) for (int u = x - reach; u <= x + reach; u++)
                if (u >= 0 && v >= 0 && u < nx && v < ny && (u - x) * (u - x) + (v - y) * (v - y) <= reach * reach) r->way[v * nx + u] = 1;
            if (back[k] == k) break;
        }
    }
#undef NEAREST
    free(shut); free(back); free(queue);
    return missed;
}

/* Takes the last thing away again. */
void undo(Room *r) {
    if (r->takens && r->taken[r->takens - 1].piece == r->pieces - 1) r->takens--;
    r->pieces--;
}

/* Each of these tries a number of places and returns the piece, or -1 if nothing fitted.
   walls: which are allowed, a bit each. near: x along the wall, or not a number, and how far
   from there. corner: how often to go for the end of a wall. careless: how many degrees it may
   be turned. careful: it stays out of the walkways. */

int against_wall(Room *r, int shape, uint64_t walls, double near, double spread, double corner, double careless, int careful, int tries) {
    const Shape *s = shapes + shape;
    double half = (s->hi[0] - s->lo[0]) / 2, mid = (s->hi[0] + s->lo[0]) / 2, m[12], lo[3], hi[3];
    while (tries--) {
        int k = one_of(r, walls);
        if (k < 0) return -1;
        const Wall *w = r->side + k;
        double reach = w->length / 2 - half - 0.03, turn = careless ? between(r, -careless, careless) : 0, lean = fabs(sin(turn * M_PI / 180)) * half;
        if (reach < 0) continue;
        double x = isnan(near) ? between(r, -reach, reach) : fmax(-reach, fmin(reach, near + between(r, -spread, spread)));
        if (corner && unit(r) < corner) x = (unit(r) < 0.5 ? -1 : 1) * fmax(0, reach - fabs(bell(r)) * 0.12 - lean);
        on_wall(r, k, x - mid, 0.0005, fmax(w->sticks, 0.02 * (w->sticks == 0)) + between(r, 0.005, 0.04) + s->hi[1] + lean, m);
        if (turn) placed(m[3], m[7], m[11], w->turn + turn, m);
        around(m, s->lo, s->hi, lo, hi);
        if (is_free(r, lo, hi, -1, 0.012) && inside(r, lo, hi) && !(careful && in_way(r, lo, hi))) {
            r->wall = k; r->along = x;
            return put(r, shape, m, 1);
        }
    }
    return -1;
}

/* Anywhere on the floor of the area. near: a spot to stand close to, or null. edge: how often
   to insist on a place by a wall. */
int on_floor(Room *r, int shape, const double *near, double edge, int careful, int tries) {
    const Shape *s = shapes + shape;
    double m[12], lo[3], hi[3];
    while (tries--) {
        double x, y;
        if (near) {
            double a = between(r, 0, 2 * M_PI), far = between(r, 0.4, 1.0);
            x = near[0] + far * cos(a); y = near[1] + far * sin(a);
        } else {
            x = between(r, r->area[0], r->area[2]); y = between(r, r->area[1], r->area[3]);
            if (unit(r) < edge && fmin(fmin(x - r->area[0], r->area[2] - x), fmin(y - r->area[1], r->area[3] - y)) > 0.7) continue;
        }
        placed(x, y, 0.0005, between(r, 0, 360), m);
        around(m, s->lo, s->hi, lo, hi);
        if (is_free(r, lo, hi, -1, 0.03) && inside(r, lo, hi) && !(careful && in_way(r, lo, hi))) return put(r, shape, m, 1);
    }
    return -1;
}

/* On the floor in this very place, turned this way, if it is free. */
int stand(Room *r, int shape, double x, double y, double degrees) {
    const Shape *s = shapes + shape;
    double m[12], lo[3], hi[3];
    placed(x, y, 0.0005, degrees, m);
    around(m, s->lo, s->hi, lo, hi);
    return is_free(r, lo, hi, -1, 0.012) && inside(r, lo, hi) ? put(r, shape, m, 1) : -1;
}

/* On a flat part of another piece: all of its foot supported, nothing in its way. On a wire
   shelf the foot must be two gaps wide, so that there is a wire on both sides of its middle. */
/* want: 1 only the lower half of its surfaces, -1 the upper, 0 any. */
int on_top(Room *r, int shape, int host, int face, int want, int tries) {
    const Shape *s = shapes + shape, *u = shapes + r->piece[host].shape;
    double all = 0, m[12], lo[3], hi[3], low[3];
    for (int k = 0; k < u->levels; k++) all += u->level[7 * k + 1];
    if (!u->levels) return -1;
    double under = 1e30, over = -1e30;
    for (int k = 0; k < u->levels; k++) { under = fmin(under, u->level[7 * k]); over = fmax(over, u->level[7 * k]); }
    copy(s->lo, low);
    low[2] += 0.006;
    if (low[2] > s->hi[2]) low[2] = s->hi[2];
    double feet[5][2] = {{s->foot[0], s->foot[1]}, {s->foot[0], s->foot[3]}, {s->foot[2], s->foot[1]}, {s->foot[2], s->foot[3]},
                         {(s->foot[0] + s->foot[2]) / 2, (s->foot[1] + s->foot[3]) / 2}};
    double narrow = fmin(s->foot[2] - s->foot[0], s->foot[3] - s->foot[1]);
    while (tries--) {
        double pick = unit(r) * all, down[3] = {0, 0, -1};
        int k = 0;
        while (k < u->levels - 1 && (pick -= u->level[7 * k + 1]) > 0) k++;
        const double *top = u->level + 7 * k;
        int wires = top[2] > 0;
        if (want * (top[0] - (under + over) / 2) > 0.01) continue;
        if (wires && narrow < 2 * top[2]) continue;
        double z = top[0], x = wires ? between(r, top[3], top[5]) : between(r, u->lo[0], u->hi[0]);
        double y = wires ? between(r, top[4], top[6]) : between(r, u->lo[1], u->hi[1]);
        placed(x, y, z, face ? 14 * bell(r) : between(r, 0, 360), m);
        int held = 1;
        for (int n = 0; n < 5 && held; n++) {
            double p[3] = {feet[n][0], feet[n][1], s->lo[2] + 0.02}, from[3];
            point(m, p, from);
            if (wires) { held = from[0] > top[3] && from[0] < top[5] && from[1] > top[4] && from[1] < top[6]; continue; }
            double far = ray_shape(u, from, down, 0.026), at = from[2] - far;
            held = far < 0.026 && fabs(at - z) <= 0.0045;
            if (held && at > z) { z = at; m[11] = z; }
        }
        if (!held) continue;
        m[11] = z - s->lo[2] + 0.0004;
        if (box_in_shape(u, m, low, s->hi)) continue;
        times(r->piece[host].m, m, m);
        around(m, s->lo, s->hi, lo, hi);
        if (is_free(r, lo, hi, host, 0.006) && inside(r, lo, hi)) return put(r, shape, m, 1);
    }
    return -1;
}

/* Fixed to a wall, its origin between the two heights. */
int hang(Room *r, int shape, double low, double high, uint64_t walls, double near, double spread, int tries) {
    const Shape *s = shapes + shape;
    double wide = s->hi[0] - s->lo[0], m[12], lo[3], hi[3];
    while (tries--) {
        int k = one_of(r, walls);
        if (k < 0) return -1;
        const Wall *w = r->side + k;
        double half = w->length / 2 - 0.08;
        if (wide > 2 * half || wide < w->least_wide) continue;          /* small things would hang free between studs */
        double x = between(r, -half - s->lo[0], half - s->hi[0]), z;
        if (!isnan(near)) x = fmax(-half - s->lo[0], fmin(half - s->hi[0], near + between(r, -spread, spread)));
        z = between(r, low, high);
        on_wall(r, k, x, z, (z + s->lo[2] > w->flat_above ? 0 : w->sticks) + 0.0005, m);
        around(m, s->lo, s->hi, lo, hi);
        if (is_free(r, lo, hi, -1, 0.012) && hi[2] < r->under && lo[2] > 0 && !in_solid(r, lo, hi, 0.05)) {
            r->wall = k; r->along = x;
            return put(r, shape, m, 1);
        }
    }
    return -1;
}

int from_ceiling(Room *r, int shape, int edge, int tries) {
    const Shape *s = shapes + shape;
    double m[12], lo[3], hi[3];
    while (tries--) {
        int across = !(r->joists || unit(r) < 0.7);
        double turn = across ? (unit(r) < 0.5 ? 90 : -90) : (unit(r) < 0.5 ? 0 : 180);
        double cx = (r->area[0] + r->area[2]) / 2, cy = (r->area[1] + r->area[3]) / 2;
        double rx = (r->area[2] - r->area[0]) / 2 - (s->hi[across] - s->lo[across]) / 2 - 0.02, ry = (r->area[3] - r->area[1]) / 2 - (s->hi[!across] - s->lo[!across]) / 2 - 0.05;
        if (rx < 0 || ry < 0) continue;
        double x = cx + between(r, -rx, rx), y = cy + between(r, -ry, ry), span = r->wide + 0.24;
        if (edge) y = cy + (unit(r) < 0.5 ? -1 : 1) * between(r, fmax(ry - 0.25, 0), ry);
        if (r->joists == 4) {                                             /* screwed to a joist, not to the air between */
            int many = (int)(span / 0.42);
            double step = (span - 0.06) / many, first = -span / 2 + 0.03;
            x = first + round((x - first) / step) * step;
        } else if (r->joists == 5) {
            double side = span / 2 - 0.3;
            x = fabs(x) < side / 2 ? 0 : copysign(side, x);
        }
        placed(x, y, r->under - 0.0005, turn, m);
        around(m, s->lo, s->hi, lo, hi);
        if (fabs(x - cx) <= rx && is_free(r, lo, hi, -1, 0.03) && !in_solid(r, lo, hi, 0.001)) return put(r, shape, m, 1);
    }
    return -1;
}

int wall_of(const Room *r) { return r->wall; }
double along_of(const Room *r) { return r->along; }
int pieces(const Room *r) { return r->pieces; }
void places(const Room *r, double *m, int *shape) {
    for (int k = 0; k < r->pieces; k++) { memcpy(m + 12 * k, r->piece[k].m, 12 * sizeof(double)); shape[k] = r->piece[k].shape; }
}

/* How much is close to a spot: 0 for nothing within reach. */
double crowding(const Room *r, const double *spot, double reach) {
    double near = 0;
    for (int n = 0; n < r->takens; n++) {
        const Taken *t = r->taken + n;
        double g = 0;
        if (t->piece < 0) continue;
        for (int i = 0; i < 3; i++) { double d = fmax(0, fmax(t->lo[i] - spot[i], spot[i] - t->hi[i])); g += d * d; }
        near += fmax(0, reach - sqrt(g)) / reach;
    }
    return near;
}

/* ---- flying in it --------------------------------------------------------------------- */

/* How far each ray gets before it meets something, at most limit. way: length 1 each.
   what, if given: which piece that is, or -1. */
/* Many rays from one point. What none of them can reach is left out first, and the rest is
   tried nearest first. */
typedef struct { double far; int piece; } Near;
static int nearer(const void *a, const void *b) {
    double d = ((const Near *)a)->far - ((const Near *)b)->far;
    return d < 0 ? -1 : d > 0 ? 1 : ((const Near *)a)->piece - ((const Near *)b)->piece;
}
static void look(const Room *r, const double *from, const double *way, int count, double limit, double *far, int *what) {
    static _Thread_local Near *near; static _Thread_local int near_room;
    if (near_room < r->pieces) near = realloc(near, (near_room = 2 * r->pieces) * sizeof(Near));
    double axis[3] = {0, 0, 0}, narrow = 1;                               /* the cone around the rays */
    for (int n = 0; n < count; n++) for (int i = 0; i < 3; i++) axis[i] += way[3 * n + i];
    double size = sqrt(dot(axis, axis));
    for (int i = 0; i < 3; i++) axis[i] /= size + 1e-300;
    for (int n = 0; n < count; n++) {
        double c = dot(axis, way + 3 * n) / sqrt(dot(way + 3 * n, way + 3 * n));
        narrow = c < narrow ? c : narrow;
    }
    double wide = narrow > 0 && size > 1e-9 ? acos(narrow) + 1e-6 : 4;
    int many = 0;
    for (int k = 0; k < r->pieces; k++) {
        const Piece *p = r->piece + k;
        double g = 0, mid[3], ball = 0;
        for (int i = 0; i < 3; i++) {
            double below = p->lo[i] - from[i], above = from[i] - p->hi[i], d = below > above ? below : above, half = (p->hi[i] - p->lo[i]) / 2;
            if (d > 0) g += d * d;
            mid[i] = p->lo[i] + half - from[i]; ball += half * half;
        }
        if (g >= limit * limit) continue;
        double off = sqrt(dot(mid, mid)); ball = sqrt(ball);
        if (wide < 3 && off > ball) {
            double c = dot(mid, axis) / off;
            if (acos(c < -1 ? -1 : c > 1 ? 1 : c) > wide + asin(ball / off)) continue;
        }
        near[many].far = sqrt(g); near[many++].piece = k;
    }
    qsort(near, many, sizeof(Near), nearer);
    for (int n = 0; n < count; n++, way += 3) {
        double best = limit, over[3], long_ = sqrt(dot(way, way));
        int met = -1;
        for (int i = 0; i < 3; i++) over[i] = 1 / (fabs(way[i]) > 1e-12 ? way[i] : copysign(1e-12, way[i]));
        for (int k = 0; k < many && near[k].far <= best * long_ + 1e-9; k++) {
            const Piece *p = r->piece + near[k].piece;
            double a = 0, b = best;
            for (int i = 0; i < 3; i++) {
                double t = (p->lo[i] - from[i]) * over[i], u = (p->hi[i] - from[i]) * over[i];
                double in = t < u ? t : u, out = t < u ? u : t;
                a = in > a ? in : a; b = out < b ? out : b;
            }
            if (a > b + 1e-9) continue;
            double start[3], along[3];
            point(p->w, from, start);
            arrow(p->w, way, along);                                      /* not made length 1, so distances stay metres in the room */
            double got = ray_shape(shapes + p->shape, start, along, best);
            if (got < best) { best = got; met = near[k].piece; }
        }
        far[n] = best;
        if (what) what[n] = met;
    }
}
void rays(const Room *r, const double *from, const double *way, int count, double limit, double *far) {
    look(r, from, way, count, limit, far, NULL);
}

/* The same for many sensors, each in a room of its own, on several cores. count: rays per sensor. */
void looks(const Room *const *r, const double *from, const double *way, int sensors, int count, double limit, double *far, int *what) {
    #pragma omp parallel for schedule(dynamic, 1) num_threads(sensors < 8 ? sensors : 8) if (sensors > 1)
    for (int k = 0; k < sensors; k++)
        look(r[k], from + 3 * k, way + 3 * (long)count * k, count, limit, far + (long)count * k, what + (long)count * k);
}

/* Straight down from each propeller: how far to the nearest surface, at most limit. */
void below(const Room *r, const double *pos, const double *rot, const double *rotor, double limit, double *far) {
    double down[3] = {0, 0, -1};
    for (int k = 0; k < 4; k++, rotor += 3) {
        double from[3];
        for (int i = 0; i < 3; i++) from[i] = pos[i] + dot(rot + 3 * i, rotor);
        rays(r, from, down, 1, limit, far + k);
    }
}

/* Visits every triangle near a spot, moved so that the spot is the origin (and turned back
   by rot, if given). lo and hi: the box that matters, about the spot, in the room's directions. */
typedef int (*Visit)(double v[3][3], const void *what);
static int visit(const Room *r, const double *spot, const double *rot, const double *lo, const double *hi, Visit check, const void *what) {
    for (int k = 0; k < r->pieces; k++) {
        const Piece *p = r->piece + k;
        double low[3], high[3];
        int apart = 0;
        for (int i = 0; i < 3; i++) apart |= p->lo[i] > spot[i] + hi[i] || p->hi[i] < spot[i] + lo[i];
        if (apart) continue;
        const Shape *s = shapes + p->shape;
        double a[3], b[3];
        for (int i = 0; i < 3; i++) { a[i] = spot[i] + lo[i]; b[i] = spot[i] + hi[i]; }
        around(p->w, a, b, low, high);
        int stack[64], top = 0;
        stack[top++] = 0;
        while (top) {
            const Node *n = s->node + stack[--top];
            apart = 0;
            for (int i = 0; i < 3; i++) apart |= n->lo[i] > high[i] || n->hi[i] < low[i];
            if (apart) continue;
            if (!n->count) { stack[top++] = n->first; stack[top++] = n->first + 1; continue; }
            for (int t = n->first; t < n->first + n->count; t++) {
                double v[3][3];
                for (int c = 0; c < 3; c++) {
                    double q[3] = {s->tri[9 * t + 3 * c], s->tri[9 * t + 3 * c + 1], s->tri[9 * t + 3 * c + 2]}, g[3];
                    point(p->m, q, g);
                    sub(g, spot, g);
                    if (rot) for (int i = 0; i < 3; i++) v[c][i] = rot[i] * g[0] + rot[3 + i] * g[1] + rot[6 + i] * g[2];
                    else copy(g, v[c]);
                }
                if (check(v, what)) return 1;
            }
        }
    }
    return 0;
}

static int within(double v[3][3], const void *what) { double gap = *(const double *)what; return triangle_distance(v) < gap * gap; }

/* 1 if there is nothing within gap of the spot. */
int is_clear(const Room *r, const double *spot, double gap) {
    double lo[3] = {-gap, -gap, -gap}, hi[3] = {gap, gap, gap};
    return !visit(r, spot, 0, lo, hi, within, &gap);
}

/* Can the drone fly straight from one spot to another? body: how far from its middle it reaches. */
static int way_free(const Room *r, const double *from, const double *to, double body) {
    static const double off[5][2] = {{0, 0}, {1, 0}, {-1, 0}, {0, 1}, {0, -1}}, z[3] = {0, 0, 1}, x[3] = {1, 0, 0};
    double way[3], side[3], up[3];
    sub(to, from, way);
    double far = sqrt(dot(way, way));
    if (far <= 1e-6) return 1;
    for (int i = 0; i < 3; i++) way[i] /= far;
    cross(way, fabs(way[2]) < 0.9 ? z : x, side);
    double size = sqrt(dot(side, side));
    for (int i = 0; i < 3; i++) side[i] /= size;
    cross(side, way, up);
    for (int n = 0; n < 5; n++) {
        double start[3], got;
        for (int i = 0; i < 3; i++) start[i] = from[i] + body * (off[n][0] * side[i] + off[n][1] * up[i]);
        rays(r, start, way, 1, far, &got);
        if (got < far) return 0;
    }
    return 1;
}
/* The same, and is nothing within gap of where it ends? */
int can_fly(const Room *r, const double *from, const double *to, double gap, double body) { return is_clear(r, to, gap) && way_free(r, from, to, body); }

/* A random spot in the air. from: only spots in plain view of there, with space for the
   drone all the way, and at most reach away; or null for anywhere outside the furniture.
   outside: how often that is in the yard, under the open sky, and not in the building; 0 to 1.
   Returns 0 if none was found. */
int spot(Room *r, const double *from, double reach, double lowest, double highest, double gap, double body, double outside, int tries, double *out) {
    double under = fmin(highest, r->under - gap);                         /* the ceiling */
    int yard = !from && r->insides && outside > 0 && unit(r) < outside;
    const double *y = r->yard;
    while (tries--) {
        double p[3], way[3], far = 0;
        if (from) {
            for (int i = 0; i < 3; i++) way[i] = bell(r);
            double size = sqrt(dot(way, way)) + 1e-9;
            far = between(r, fmin(0.2, reach), reach);
            for (int i = 0; i < 3; i++) p[i] = from[i] + way[i] / size * far;
            p[2] = fmax(lowest, fmin(in_building(r, p) ? under : highest, p[2]));
        } else if (yard) {
            p[0] = between(r, y[0], y[2]); p[1] = between(r, y[1], y[3]); p[2] = between(r, lowest, highest);
        } else {
            p[0] = between(r, -r->wide / 2, r->wide / 2); p[1] = between(r, -r->deep / 2, r->deep / 2);
            p[2] = between(r, lowest, under);
        }
        int in = in_building(r, p);
        if (in ? yard || fabs(p[0]) > r->wide / 2 - gap || fabs(p[1]) > r->deep / 2 - gap
               : (!from && !yard) || p[0] < y[0] + gap || p[1] < y[1] + gap || p[0] > y[2] - gap || p[1] > y[3] - gap) continue;
        double low[3] = {p[0] - gap, p[1] - gap, p[2]}, top[3] = {p[0] + gap, p[1] + gap, p[2]};
        if (in && in_solid(r, low, top, 0)) continue;                     /* in a wall */
        if (yard) {                                                       /* not in a car, a closed shed or under a trailer */
            static const double up[3] = {0, 0, 1};
            double sky;
            rays(r, p, up, 1, 30, &sky);
            if (sky < 30) continue;
        }
        if (!from && crowding(r, p, gap) > 0) continue;                   /* not inside a cabinet or under a bench */
        if (!is_clear(r, p, gap)) continue;
        if (from && !way_free(r, from, p, body)) continue;
        copy(p, out);
        return 1;
    }
    return 0;
}

/* ---- touching: is any solid part of the drone in contact with a triangle? ---------------- */

typedef struct { int parts; int *start; double (*spot)[3]; double (*lo)[3], (*hi)[3], low[3], high[3]; } Body;

/* A body made of convex parts, each given by its corners. start has parts + 1 numbers. */
Body *new_body(const double *spots, const int *start, int parts) {
    Body *b = calloc(1, sizeof(Body));
    b->parts = parts;
    b->start = malloc((parts + 1) * sizeof(int));
    memcpy(b->start, start, (parts + 1) * sizeof(int));
    b->spot = malloc(start[parts] * sizeof *b->spot);
    memcpy(b->spot, spots, start[parts] * sizeof *b->spot);
    b->lo = malloc(parts * sizeof *b->lo);
    b->hi = malloc(parts * sizeof *b->hi);
    for (int i = 0; i < 3; i++) { b->low[i] = 1e30; b->high[i] = -1e30; }
    for (int k = 0; k < parts; k++)
        for (int i = 0; i < 3; i++) {
            double a = 1e30, c = -1e30;
            for (int n = start[k]; n < start[k + 1]; n++) { a = fmin(a, b->spot[n][i]); c = fmax(c, b->spot[n][i]); }
            b->lo[k][i] = a; b->hi[k][i] = c;
            b->low[i] = fmin(b->low[i], a); b->high[i] = fmax(b->high[i], c);
        }
    return b;
}

/* GJK: do two convex things overlap? s holds up to 4 corners of their difference, the newest
   last; way is where to look for the next one. */
static int on_line(double s[4][3], int *n, double *way) {
    double *a = s[1], *b = s[0], ab[3], ao[3] = {-a[0], -a[1], -a[2]}, t[3];
    sub(b, a, ab);
    if (dot(ab, ao) > 0) { cross(ab, ao, t); cross(t, ab, way); }
    else { copy(a, s[0]); *n = 1; copy(ao, way); }
    return 0;
}
static int on_triangle(double s[4][3], int *n, double *way) {
    double a[3], b[3], c[3], ab[3], ac[3], up[3], ao[3], t[3];
    copy(s[2], a); copy(s[1], b); copy(s[0], c);
    sub(b, a, ab); sub(c, a, ac);
    cross(ab, ac, up);
    for (int i = 0; i < 3; i++) ao[i] = -a[i];
    cross(up, ac, t);
    int line = 0;
    if (dot(t, ao) > 0) {
        if (dot(ac, ao) > 0) { copy(c, s[0]); copy(a, s[1]); *n = 2; cross(ac, ao, t); cross(t, ac, way); return 0; }
        line = 1;
    } else { cross(ab, up, t); line = dot(t, ao) > 0; }
    if (line) { copy(b, s[0]); copy(a, s[1]); *n = 2; return on_line(s, n, way); }
    *n = 3;
    if (dot(up, ao) > 0) copy(up, way);
    else { copy(b, s[0]); copy(c, s[1]); for (int i = 0; i < 3; i++) way[i] = -up[i]; }
    return 0;
}
static int in_corner(double s[4][3], int *n, double *way) {
    double a[3], b[3], c[3], d[3], ab[3], ac[3], ad[3], ao[3], t[3];
    copy(s[3], a); copy(s[2], b); copy(s[1], c); copy(s[0], d);
    sub(b, a, ab); sub(c, a, ac); sub(d, a, ad);
    for (int i = 0; i < 3; i++) ao[i] = -a[i];
    cross(ab, ac, t);
    if (dot(t, ao) > 0) { copy(c, s[0]); copy(b, s[1]); copy(a, s[2]); *n = 3; return on_triangle(s, n, way); }
    cross(ac, ad, t);
    if (dot(t, ao) > 0) { copy(d, s[0]); copy(c, s[1]); copy(a, s[2]); *n = 3; return on_triangle(s, n, way); }
    cross(ad, ab, t);
    if (dot(t, ao) > 0) { copy(b, s[0]); copy(d, s[1]); copy(a, s[2]); *n = 3; return on_triangle(s, n, way); }
    return 1;
}
static int overlap(const double (*part)[3], int count, double v[3][3]) {
    double s[4][3], way[3], p[3];
    int n = 0;
    for (int i = 0; i < 3; i++) way[i] = (v[0][i] + v[1][i] + v[2][i]) / 3 - part[0][i];
    if (dot(way, way) < 1e-30) way[0] = 1;
    for (int turn = 0; turn < 40; turn++) {
        int far = 0, low = 0;
        double most = -1e30, least = 1e30;
        for (int k = 0; k < count; k++) { double d = dot(part[k], way); if (d > most) { most = d; far = k; } }
        for (int k = 0; k < 3; k++) { double d = dot(v[k], way); if (d < least) { least = d; low = k; } }
        if (most < least) return 0;
        sub(part[far], v[low], p);
        copy(p, s[n++]);
        if (n == 1) for (int i = 0; i < 3; i++) way[i] = -p[i];
        else if (n == 2) on_line(s, &n, way);
        else if (n == 3) on_triangle(s, &n, way);
        else if (in_corner(s, &n, way)) return 1;
        double size = dot(way, way);
        if (size < 1e-36) return 1;                                       /* exactly touching */
        size = 1 / sqrt(size);
        for (int i = 0; i < 3; i++) way[i] *= size;
    }
    return 1;                                                             /* closer than numbers can tell */
}

static int against_body(double v[3][3], const void *what) {
    const Body *b = what;
    double lo[3], hi[3];
    for (int i = 0; i < 3; i++) {
        lo[i] = fmin(v[0][i], fmin(v[1][i], v[2][i])); hi[i] = fmax(v[0][i], fmax(v[1][i], v[2][i]));
        if (lo[i] > b->high[i] || hi[i] < b->low[i]) return 0;
    }
    for (int k = 0; k < b->parts; k++) {
        int apart = 0;
        for (int i = 0; i < 3; i++) apart |= lo[i] > b->hi[k][i] || hi[i] < b->lo[k][i];
        if (!apart && overlap((const double (*)[3])b->spot + b->start[k], b->start[k + 1] - b->start[k], v)) return 1;
    }
    return 0;
}

/* pos and rot (3 x 3, drone to room): where the drone is. */
int touches(const Room *r, const Body *b, const double *pos, const double *rot) {
    double m[12] = {rot[0], rot[1], rot[2], 0, rot[3], rot[4], rot[5], 0, rot[6], rot[7], rot[8], 0}, lo[3], hi[3];
    around(m, b->low, b->high, lo, hi);
    return visit(r, pos, rot, lo, hi, against_body, b);
}

/* No grass where something lies on the lawn: marks the squares whose middle is in one of these triangles, or nearly. x, y: the middles. */
void mow(const double *flat, int many, const double *x, const double *y, int wide, int high, double side, unsigned char *bare) {
    for (int k = 0; k < many; k++) {
        const double *p = flat + 6 * (size_t)k;
        double lo[2], hi[2], way = (p[2] - p[0]) * (p[5] - p[1]) > (p[3] - p[1]) * (p[4] - p[0]) ? 1 : -1, near[3];
        for (int c = 0; c < 2; c++) lo[c] = fmin(p[c], fmin(p[2 + c], p[4 + c])) - side / 2, hi[c] = fmax(p[c], fmax(p[2 + c], p[4 + c])) + side / 2;
        for (int e = 0; e < 3; e++) near[e] = -0.4 * side * hypot(p[(2 * e + 2) % 6] - p[2 * e], p[(2 * e + 3) % 6] - p[2 * e + 1]);
        int first = (int)fmin(fmax((lo[0] - x[0]) / side - 1, 0), wide), row = (int)fmin(fmax((lo[1] - y[0]) / side - 1, 0), high);
        for (int j = row; j < high && y[j] <= hi[1]; j++) for (int i = first; i < wide && x[i] <= hi[0]; i++) {
            if (y[j] < lo[1] || x[i] < lo[0]) continue;
            int in = 1;
            for (int e = 0; e < 3; e++) {
                const double *a = p + 2 * e, *b = p + (2 * e + 2) % 6;
                in &= way * ((b[0] - a[0]) * (y[j] - a[1]) - (b[1] - a[1]) * (x[i] - a[0])) > near[e];
            }
            bare[(size_t)j * wide + i] |= in;
        }
    }
}
