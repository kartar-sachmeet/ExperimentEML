"""Run the deterministic materials and radiation comparison on the Vulkan device."""
import json
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from eml.emergence_script import summary


def main():
    report = summary()
    dest = Path(__file__).with_name("materials_radiation_emergence_summary.json")
    with NamedTemporaryFile("w", dir=dest.parent, prefix=".emergence-", delete=False) as tmp:
        json.dump(report,tmp,allow_nan=False,ensure_ascii=False,indent=1)
        tmp.write("\n")
    Path(tmp.name).replace(dest)
    shared = report["commonalities"]
    print(report["device"]["device_name"])
    print(f'{shared["separate_model_gates"]} separate gates, {shared["joint_dag_gates"]} joint '
          f'({shared["model_gate_reduction"]:.2%} reduction)')
    print("Finite-time regime counts",report["phase_diagram"]["counts"])
    print(dest)


if __name__ == "__main__":
    main()
