"""Compare bounded reference loops with convolution on synthetic rasters."""
from time import perf_counter
import numpy as np
from tglcc_modern import neighborhood_suitability


def main():
    raster = np.random.default_rng(42).choice([1,2,8],size=(120,160))
    start = perf_counter()
    reference = np.zeros((3,*raster.shape))
    for y,x in np.ndindex(raster.shape):
        window = raster[max(0,y-1):y+2,max(0,x-1):x+2]
        for i,code in enumerate([1,2,8]):
            reference[i,y,x] = np.count_nonzero(window == code)*100/9
    slow = perf_counter()-start
    start = perf_counter()
    actual = neighborhood_suitability(raster,[1,2,8])
    fast = perf_counter()-start
    np.testing.assert_allclose(reference,actual)
    print(f"Reference: {slow:.6f}s; convolution: {fast:.6f}s; ratio: {slow/fast:.2f}x")


if __name__ == "__main__":
    main()
