"""Create a reproducible synthetic land-use scenario and figure."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from tglcc_modern import allocate_transitions, neighborhood_suitability


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=Path("demo_output"))
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    rng = np.random.default_rng(42)
    initial = rng.choice([1,2,8],size=(40,40),p=[.5,.35,.15])
    scores = neighborhood_suitability(initial,[1,2,8])
    result = allocate_transitions(initial,scores,[1,2,8],{(1,8):30,(2,1):20})
    fig,axes = plt.subplots(1,3,figsize=(11,4))
    for ax,data,title in zip(axes,[initial,scores[2],result.raster],
                             ["Initial classes","Built-up prevalence (%)","Scenario classes"]):
        image = ax.imshow(data,interpolation="nearest")
        ax.set_title(title)
        fig.colorbar(image,ax=ax,shrink=.7)
    fig.suptitle("Synthetic scenario — not a Taiwan forecast")
    fig.tight_layout()
    fig.savefig(args.output/"scenario.png",dpi=150)
    plt.close(fig)
    report = [{"source":a,"destination":b,"fulfilled":n,"unfulfilled":result.unfulfilled[a,b]}
              for (a,b),n in result.fulfilled.items()]
    (args.output/"allocation.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
