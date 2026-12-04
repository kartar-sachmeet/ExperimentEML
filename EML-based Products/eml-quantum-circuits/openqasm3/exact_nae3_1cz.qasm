// Note: Willow-routed interference/mixer circuit; insert input-dependent phase oracle O_x between query layers.
OPENQASM 3.0;
include "stdgates.inc";
qubit[105] q;
bit[2] c;
h q[48];
h q[49];
cz q[48], q[49];
h q[49];
h q[49];
c[0] = measure q[48];
c[1] = measure q[49];
