/* EML-Integrators: Header-Only Certified Symplectic Integrators (C99/C++)
 * Epistemic Grade: CERTIFIED_ARB_256B (ExperimentEML / TRUST_BOUNDARY.md)
 *
 * Includes:
 *   - EML-4S      : 4-stage 4th-order (general / quantum / Cardano-closed a0=19/110)
 *   - EML-RKN-4S  : 4-stage 4th-order (separable H=T(p)+V(q) / N-body / MD / HMC; a0=47/250)
 *   - EML-5S      : 5-stage 4th-order (beats Suzuki-4 at equal cost)
 *   - EML-6S      : 6-stage 4th-order (ultra-low BCH-5 error)
 *   - EML-O6-9S   : 9-stage 6th-order (2.56x lower BCH-7 norm than Yoshida-6)
 */
#ifndef EML_INTEGRATORS_H
#define EML_INTEGRATORS_H

#include <stddef.h>

typedef struct {
    const char *name;
    int order;
    int stages;
    const double *a; /* length = stages + 1 */
    const double *b; /* length = stages     */
} eml_splitting_scheme_t;

static const double EML_4S_A[5] = {
    0.17272727272727273, -0.14564745196629725, 0.94584035847804904,
    -0.14564745196629725, 0.17272727272727273
};
static const double EML_4S_B[4] = {
    0.60199446085317809, -0.10199446085317809,
    -0.10199446085317809, 0.60199446085317809
};

static const double EML_RKN_4S_A[5] = {
    0.18800000000000000, -0.022046104321321484, 0.66809220864264297,
    -0.022046104321321484, 0.18800000000000000
};
static const double EML_RKN_4S_B[4] = {
    0.99185085978022190, -0.49185085978022190,
    -0.49185085978022190, 0.99185085978022190
};

static const double EML_5S_A[6] = {
    0.28125000000000000, -0.12807881773399016, 0.34682881773399016,
    0.34682881773399016, -0.12807881773399016, 0.28125000000000000
};
static const double EML_5S_B[5] = {
    -0.07506621788620874, 0.37624587575345764, 0.39764068426550220,
    0.37624587575345764, -0.07506621788620874
};

static const double EML_6S_A[7] = {
    0.08000000000000000, 0.19760479041916168, -0.10945273631840796,
    0.66369589179849250, -0.10945273631840796, 0.19760479041916168,
    0.08000000000000000
};
static const double EML_6S_B[6] = {
    0.16519467621083964, 0.40128724549628253, -0.06648192170712217,
    -0.06648192170712217, 0.40128724549628253, 0.16519467621083964
};

static const double EML_O6_9S_A[10] = {
    0.27771970323422620, 0.40543486254470884, -0.30265751369671060,
    -0.39669629930410455, 0.51619924722188020, 0.51619924722188020,
    -0.39669629930410455, -0.30265751369671060, 0.40543486254470884,
    0.27771970323422620
};
static const double EML_O6_9S_B[9] = {
    0.55543940646845240, 0.25543031862096520, -0.86074534601438650,
    0.06735274740617739, 0.96504574703758300, 0.06735274740617739,
    -0.86074534601438650, 0.25543031862096520, 0.55543940646845240
};

static const eml_splitting_scheme_t EML_SCHEME_4S     = {"EML-4S",     4, 4, EML_4S_A,     EML_4S_B};
static const eml_splitting_scheme_t EML_SCHEME_RKN_4S = {"EML-RKN-4S", 4, 4, EML_RKN_4S_A, EML_RKN_4S_B};
static const eml_splitting_scheme_t EML_SCHEME_5S     = {"EML-5S",     4, 5, EML_5S_A,     EML_5S_B};
static const eml_splitting_scheme_t EML_SCHEME_6S     = {"EML-6S",     4, 6, EML_6S_A,     EML_6S_B};
static const eml_splitting_scheme_t EML_SCHEME_O6_9S  = {"EML-O6-9S",  6, 9, EML_O6_9S_A,  EML_O6_9S_B};

typedef void (*eml_grad_v_fn)(const double *q, double *grad_out, size_t dim, void *ctx);

static inline void eml_symplectic_step(
    double *q,
    double *p,
    double *grad_buf,
    size_t dim,
    double dt,
    double inv_mass,
    eml_grad_v_fn grad_v,
    void *ctx,
    const eml_splitting_scheme_t *scheme
) {
    for (int s = 0; s < scheme->stages; ++s) {
        double da = scheme->a[s] * dt * inv_mass;
        for (size_t i = 0; i < dim; ++i) q[i] += da * p[i];
        grad_v(q, grad_buf, dim, ctx);
        double db = scheme->b[s] * dt;
        for (size_t i = 0; i < dim; ++i) p[i] -= db * grad_buf[i];
    }
    double da_last = scheme->a[scheme->stages] * dt * inv_mass;
    for (size_t i = 0; i < dim; ++i) q[i] += da_last * p[i];
}

#endif /* EML_INTEGRATORS_H */
