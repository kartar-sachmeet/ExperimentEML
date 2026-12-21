"""KLayout batch macro. Merge the routed DEF for inspection, without signoff."""
import importlib.util
import os
from pathlib import Path
import pya

platform = Path(os.environ["SKY"]).resolve()
spec = importlib.util.spec_from_file_location("orfs", platform/"def2stream.py")
orfs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(orfs)
tech = (platform/"sky130hd.lyt").read_text()
lef = "".join(f"<lef-files>{platform}/lef/{name}</lef-files>" for name in
              ["sky130_fd_sc_hd.tlef", "sky130_fd_sc_hd_merged.lef"])
Path("preview.lyt").write_text(tech.replace("<lef-files>merged.lef</lef-files>", lef))
top = "tt_um_r1_dot"
file = "preview.gds"
errors = orfs.merge_gds(pya, "preview.lyt", "", "route.def", top,
                        str(platform/"gds/sky130_fd_sc_hd.gds"), "", file)
if errors:
    raise RuntimeError(f"Stream merge errors {errors}")
layout = pya.Layout()
layout.read(file)
cell = layout.top_cell()
if cell.name != top or cell.is_empty():
    raise RuntimeError("missing chip geometry")
print("PREVIEW", cell.name, layout.cells(), cell.dbbox())
