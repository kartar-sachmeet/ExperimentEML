OPENQASM 3.0;
include "stdgates.inc";
qubit[105] q;
// H via PhasedXZ on q[48]
// H via PhasedXZ on q[49]
cz q[48], q[49];
// H via PhasedXZ on q[49]
// H via PhasedXZ on q[49]
