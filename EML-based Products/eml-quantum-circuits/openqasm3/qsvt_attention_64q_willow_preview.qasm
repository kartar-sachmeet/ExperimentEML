OPENQASM 3.0;
include "stdgates.inc";
qubit[105] q;
// Ry(1.67525) via PhasedXZ on q[0]
// Ry(-0.388419) via PhasedXZ on q[1]
// H via PhasedXZ on q[1]
cz q[0], q[1];
// H via PhasedXZ on q[1]
// Ry(-2.18313) via PhasedXZ on q[1]
// Ry(1.41645) via PhasedXZ on q[2]
// Ry(-1.26044) via PhasedXZ on q[3]
// H via PhasedXZ on q[3]
cz q[2], q[3];
// H via PhasedXZ on q[3]
// Ry(-1.1469) via PhasedXZ on q[3]
// H via PhasedXZ on q[1]
cz q[0], q[1];
// H via PhasedXZ on q[1]
// H via PhasedXZ on q[0]
cz q[1], q[0];
// H via PhasedXZ on q[0]
// H via PhasedXZ on q[1]
cz q[0], q[1];
// H via PhasedXZ on q[1]
// H via PhasedXZ on q[2]
cz q[1], q[2];
// H via PhasedXZ on q[2]
// H via PhasedXZ on q[1]
// H via PhasedXZ on q[1]
cz q[0], q[1];
// H via PhasedXZ on q[1]
// H via PhasedXZ on q[0]
cz q[1], q[0];
// H via PhasedXZ on q[0]
// H via PhasedXZ on q[1]
cz q[0], q[1];
// H via PhasedXZ on q[1]
// H via PhasedXZ on q[2]
cz q[1], q[2];
// H via PhasedXZ on q[2]
// H via PhasedXZ on q[1]
cz q[2], q[1];
// H via PhasedXZ on q[1]
// ... (909 more native Willow ops)
