import numpy as np
import pytest

from tglcc_modern import (
    allocate_transitions, class_counts, coarse_class_counts, coarse_membership,
    neighborhood_suitability, reclassify, weighted_suitability,
)


def reference(raster, code):
    result = np.zeros(raster.shape)
    for y,x in np.ndindex(raster.shape):
        for yy in range(max(0,y-1), min(raster.shape[0],y+2)):
            for xx in range(max(0,x-1), min(raster.shape[1],x+2)):
                result[y,x] += (raster[yy,xx] == code)*100/9
    return result


def test_neighborhood_matches_reference():
    raster = np.random.default_rng(42).choice([1.,2.,8.,np.nan], (8,9))
    scores = neighborhood_suitability(raster, [1,2,8])
    for i,code in enumerate([1,2,8]):
        np.testing.assert_allclose(scores[i], reference(raster,code))


def test_no_boundary_wrap():
    raster = np.zeros((5,5))
    raster[0,0] = 1
    score = neighborhood_suitability(raster,[1])[0]
    assert score[0,0] == pytest.approx(100/9)
    assert score[-1,-1] == 0 and score[-1,0] == 0 and score[0,-1] == 0


def test_valid_denominator_and_mask():
    raster = [[1,np.nan],[2,1]]
    mask = [[True,True],[False,True]]
    score = neighborhood_suitability(raster,[1,2],normalization="valid",mask=mask)
    assert score[0,0,0] == 100
    assert score[1,0,0] == 0
    assert np.isnan(score[:,1,0]).all()
    assert np.isnan(neighborhood_suitability([[np.nan]],[1],normalization="valid")).all()


def test_reclassify_counts():
    result = reclassify([[1,2,4,8],[13,26,52,999]])
    np.testing.assert_allclose(result,[[1,2,2,8],[13,8,2,np.nan]],equal_nan=True)
    assert class_counts(result,[1,2,8,13,99]) == {1:1,2:3,8:2,13:1,99:0}


def test_temporal_weights():
    data = np.array([[[[10.,np.nan]]],[[[30.,40.]]]])
    np.testing.assert_allclose(weighted_suitability(data,[1,3]),[[[25,40]]])
    with pytest.raises(ValueError):
        weighted_suitability(data,[0,0])


def test_coarse_boundaries_and_counts():
    lat = [[0,1,1.1],[2,2,3]]
    lon = [[1,1,1.1],[1,2,2]]
    groups = coarse_membership(lat,lon,[0,1,2],[0,1,2])
    np.testing.assert_array_equal(groups,[[-1,0,3],[2,3,-1]])
    counts = coarse_class_counts([[1,1,2],[1,2,2]],groups,(2,2),[1,2])
    np.testing.assert_array_equal(counts,[[[1,0],[1,0]],[[0,0],[0,2]]])
    with pytest.raises(ValueError):
        coarse_membership(lat,lon,[0,2,1],[0,1,2])


def test_allocation_no_double_change_and_shortfall():
    values = [[1,1,2,13]]
    scores = np.array([[[1,1,99,1]],[[90,20,1,1]],[[80,10,80,1]]])
    result = allocate_transitions(values,scores,[1,2,8],
                                  {(1,2):1,(1,8):2,(2,1):1})
    np.testing.assert_array_equal(result.raster,[[2,8,1,13]])
    assert result.fulfilled == {(1,2):1,(1,8):1,(2,1):1}
    assert result.unfulfilled == {(1,2):0,(1,8):1,(2,1):0}


def test_deterministic_ties_and_mask():
    scores = np.ones((2,1,3))
    result = allocate_transitions([[1,1,1]],scores,[1,2],{(1,2):1},mask=[[False,True,True]])
    np.testing.assert_array_equal(result.raster,[[1,2,1]])
    with pytest.raises(ValueError):
        allocate_transitions([[1,1,1]],scores,[1,2],{(1,2):-1})


def test_invalid_rasters_and_codes():
    with pytest.raises(ValueError):
        neighborhood_suitability([1,2],[1])
    with pytest.raises(ValueError):
        neighborhood_suitability([[1]],[1,1])
