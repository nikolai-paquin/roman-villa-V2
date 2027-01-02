/* Draws triangles into a table: for every pixel which triangle lies in front, where in it, and how far away. Also counts how much sky a point sees. Compiled by lib.py into sources/people/heads/bin. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define MIN(a,b) ((a)<(b)?(a):(b))
#define MAX(a,b) ((a)>(b)?(a):(b))
/* P: x, y in pixels, z towards the eye (the larger wins). own: draw all, first one in stays (for pictures laid flat) */
void ras(const double *P, const int *F, int nf, int W, int H, int own, int *tri, float *bc, double *dep) {
  for (int i = 0; i < W * H; i++) { tri[i] = -1; dep[i] = -1e30; }
  for (int t = 0; t < nf; t++) {
    const double *a = P + 3 * F[3*t], *b = P + 3 * F[3*t+1], *c = P + 3 * F[3*t+2];
    double d = (b[1]-c[1])*(a[0]-c[0]) + (c[0]-b[0])*(a[1]-c[1]); if (fabs(d) < 1e-14) continue;
    int x0 = MAX(0, (int)floor(MIN(MIN(a[0],b[0]),c[0]) - .5)), x1 = MIN(W-1, (int)ceil(MAX(MAX(a[0],b[0]),c[0]) + .5)), y0 = MAX(0, (int)floor(MIN(MIN(a[1],b[1]),c[1]) - .5)), y1 = MIN(H-1, (int)ceil(MAX(MAX(a[1],b[1]),c[1]) + .5));
    for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
      double X = x + .5, Y = y + .5, u = ((b[1]-c[1])*(X-c[0]) + (c[0]-b[0])*(Y-c[1]))/d, v = ((c[1]-a[1])*(X-c[0]) + (a[0]-c[0])*(Y-c[1]))/d, w = 1-u-v; if (u < -1e-6 || v < -1e-6 || w < -1e-6) continue;
      int k = y*W + x; double z = u*a[2] + v*b[2] + w*c[2]; if (own ? tri[k] >= 0 : z <= dep[k]) continue; tri[k] = t; dep[k] = z; bc[3*k] = u; bc[3*k+1] = v; bc[3*k+2] = w; } }
}
/* The nearest point of a surface for each of n points, over a grid of cells of size g; within `far`. out: triangle, u, v, w, distance */
typedef struct { int n, m, *t; } Cell;
static double seg(const double *p, const double *a, const double *b, const double *c, double *o) {
  double ab[3], ac[3], ap[3]; for (int k = 0; k < 3; k++) { ab[k] = b[k]-a[k]; ac[k] = c[k]-a[k]; ap[k] = p[k]-a[k]; }
  #define DOT(x,y) (x[0]*y[0]+x[1]*y[1]+x[2]*y[2])
  double d1 = DOT(ab,ap), d2 = DOT(ac,ap), v = 0, w = 0; 
  if (d1 <= 0 && d2 <= 0) { v = w = 0; } else { double bp[3], cp[3]; for (int k = 0; k < 3; k++) { bp[k] = p[k]-b[k]; cp[k] = p[k]-c[k]; } double d3 = DOT(ab,bp), d4 = DOT(ac,bp), d5 = DOT(ab,cp), d6 = DOT(ac,cp), vc = d1*d4-d3*d2, vb = d5*d2-d1*d6, va = d3*d6-d5*d4;
    if (d3 >= 0 && d4 <= d3) { v = 1; w = 0; } else if (vc <= 0 && d1 >= 0 && d3 <= 0) { v = d1/(d1-d3); w = 0; } else if (d6 >= 0 && d5 <= d6) { v = 0; w = 1; } else if (vb <= 0 && d2 >= 0 && d6 <= 0) { v = 0; w = d2/(d2-d6); }
    else if (va <= 0 && d4-d3 >= 0 && d5-d6 >= 0) { w = (d4-d3)/((d4-d3)+(d5-d6)); v = 1-w; } else { double q = 1/(va+vb+vc); v = vb*q; w = vc*q; } }
  double s = 0; for (int k = 0; k < 3; k++) { double q = ap[k]-v*ab[k]-w*ac[k]; s += q*q; } o[0] = 1-v-w; o[1] = v; o[2] = w; return s;
}
void near_(const double *V, const int *F, int nf, const double *FN, const double *Q, const double *QN, int n, double g, double far, double agree, int *tri, double *bc, double *dist) {
  double lo[3] = {1e30,1e30,1e30}, hi[3] = {-1e30,-1e30,-1e30}; for (int i = 0; i < nf*3; i++) for (int k = 0; k < 3; k++) { double q = V[3*F[i]+k]; lo[k] = MIN(lo[k], q); hi[k] = MAX(hi[k], q); }
  int N[3]; for (int k = 0; k < 3; k++) N[k] = (int)((hi[k]-lo[k])/g) + 1; size_t all = (size_t)N[0]*N[1]*N[2]; Cell *C = calloc(all, sizeof(Cell));
  for (int t = 0; t < nf; t++) { int a[3], b[3]; for (int k = 0; k < 3; k++) { double x = V[3*F[3*t]+k], y = V[3*F[3*t+1]+k], z = V[3*F[3*t+2]+k]; a[k] = (int)((MIN(MIN(x,y),z)-lo[k])/g); b[k] = (int)((MAX(MAX(x,y),z)-lo[k])/g); }
    for (int i = a[0]; i <= b[0]; i++) for (int j = a[1]; j <= b[1]; j++) for (int l = a[2]; l <= b[2]; l++) { Cell *c = C + ((size_t)i*N[1]+j)*N[2]+l; if (c->n == c->m) { c->m = c->m ? c->m*2 : 4; c->t = realloc(c->t, c->m*sizeof(int)); } c->t[c->n++] = t; } }
  int R = (int)ceil(far/g);
  for (int q = 0; q < n; q++) { const double *p = Q+3*q; double best = far*far; tri[q] = -1; int m[3]; for (int k = 0; k < 3; k++) m[k] = (int)floor((p[k]-lo[k])/g);
    for (int r = 0; r <= R; r++) { if (r > 1 && (r-1)*g*(r-1)*g > best) break;
      for (int i = m[0]-r; i <= m[0]+r; i++) { if (i < 0 || i >= N[0]) continue; for (int j = m[1]-r; j <= m[1]+r; j++) { if (j < 0 || j >= N[1]) continue; for (int l = m[2]-r; l <= m[2]+r; l++) { if (l < 0 || l >= N[2]) continue; if (abs(i-m[0]) != r && abs(j-m[1]) != r && abs(l-m[2]) != r) continue; Cell *c = C + ((size_t)i*N[1]+j)*N[2]+l;
        for (int e = 0; e < c->n; e++) { int t = c->t[e]; if (QN) { const double *f = FN+3*t, *h = QN+3*q; if (f[0]*h[0]+f[1]*h[1]+f[2]*h[2] < agree) continue; } double o[3], d = seg(p, V+3*F[3*t], V+3*F[3*t+1], V+3*F[3*t+2], o); if (d < best) { best = d; tri[q] = t; bc[3*q] = o[0]; bc[3*q+1] = o[1]; bc[3*q+2] = o[2]; } } } } } }
    dist[q] = sqrt(best); }
  for (size_t i = 0; i < all; i++) free(C[i].t); free(C);
}
