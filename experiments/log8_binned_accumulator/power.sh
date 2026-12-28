set -uo pipefail
one(){ n=$1; vw=$2; cd /work/rt_$n; a=$(grep 'Chip area for' map.log | tail -1 | grep -o '[0-9.]*$')
 iverilog -g2012 -DDUT=$n -DVW=$vw -o gl /work/cells.v /work/src/icg_cell.v gates.v /work/src/tb_gl.sv 2>gl.err || { tail -3 gl.err; return 1; }
 vvp gl | grep FINAL_HASH > gl.hash; par=MISMATCH; [[ "$(<gl.hash)" == "$(<rtl.hash)" ]] && par=EXACT
 TOP=$n DIE_UM=100 PERIOD_NS=5.0 STAGE=power_mode1 openroad -no_init -threads 2 -exit /repo/hardware/r3_complex_pe/pnr.tcl > power.log 2>&1
 python3 - $n $par $a <<'P'
import re,sys
s=open('pnr.log').read();p=open('power.log').read()
ar=re.findall(r'Design area ([0-9.]+)',s)[-1];f=re.findall(r'fmax = ([0-9.]+)',s)[-1]
w=float(re.findall(r'^Total\s+\S+\s+\S+\s+\S+\s+(\S+)',p,re.M)[-1])
try: drc=open('drc.rpt').read().count('violation type')
except: drc='?'
u=re.findall(r'unannotated.*',p,re.I)[:1]
g={k:re.findall(r'^'+k+r'\s+\S+\s+\S+\s+\S+\s+(\S+)',p,re.M) for k in('Sequential','Combinational','Clock')}
r=f"{sys.argv[1]:9} synth {float(sys.argv[3]):8.0f} | routed {float(ar):8.0f} um2 ({float(ar)/16:6.1f}/PE) | fmax {float(f):6.1f} | {w*1e3:6.3f} mW | {w*1e12/3.2e9:.4f} pJ/MAC | drc {drc} | {sys.argv[2]} | {u} | "+' '.join(f"{k[:5]}={float(v[0])*1e3:.2f}mW" for k,v in g.items() if v)
print(r);open('/work/sum_'+sys.argv[1],'w').write(r+'\n')
P
}
grep -c CLKGATE_X1 /work/cells.v
for v in "t_base 32" "t_base29 32" "t_bin2 32" "t_bin8 32" "s_base 128" "s_bin8 128"; do set -- $v; one $1 $2 & done; wait
