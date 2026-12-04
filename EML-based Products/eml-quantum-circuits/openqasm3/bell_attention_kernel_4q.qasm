OPENQASM 3.0;
include "stdgates.inc";
qubit[105] q;
// H via PhasedXZ on q[49]
cz q[48], q[49];
// H via PhasedXZ on q[49]
// H via PhasedXZ on q[48]
cz q[49], q[48];
// H via PhasedXZ on q[48]
// H via PhasedXZ on q[49]
cz q[48], q[49];
// H via PhasedXZ on q[49]
// H via PhasedXZ on q[50]
cz q[49], q[50];
// H via PhasedXZ on q[50]
// H via PhasedXZ on q[49]
cz q[48], q[49];
// H via PhasedXZ on q[49]
// H via PhasedXZ on q[48]
cz q[49], q[48];
// H via PhasedXZ on q[48]
// H via PhasedXZ on q[49]
cz q[48], q[49];
// H via PhasedXZ on q[49]
// H via PhasedXZ on q[50]
cz q[49], q[50];
// H via PhasedXZ on q[50]
// H via PhasedXZ on q[49]
cz q[50], q[49];
// H via PhasedXZ on q[49]
// H via PhasedXZ on q[50]
cz q[49], q[50];
// H via PhasedXZ on q[50]
// H via PhasedXZ on q[51]
cz q[50], q[51];
// H via PhasedXZ on q[51]
// H via PhasedXZ on q[48]
// H via PhasedXZ on q[50]
