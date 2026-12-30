"""Geometric diagnostics for historical ward polygons only."""

import shapely

from ml.eda import describe


def check_wards(frame):
    if frame.crs is None or not frame.crs.is_geographic:
        raise ValueError("Expected geographic source CRS")
    wards = frame[["WARD", "geometry"]].copy().reset_index(drop=True)
    wards["WARD"] = wards.WARD.astype(int)
    if (
        wards.WARD.duplicated().any()
        or wards.geometry.isna().any()
        or wards.is_empty.any()
    ):
        raise ValueError("Duplicate ID or missing geometry")
    wards["invalid_source"] = ~wards.is_valid
    wards["validity_reason"] = shapely.is_valid_reason(wards.geometry.array)
    wards = wards.to_crs(32645)
    repair = ~wards.is_valid | wards.invalid_source
    wards["repair_checked"] = repair
    for i in wards.index[repair]:
        geom = shapely.make_valid(wards.geometry.iloc[i])
        parts = [
            p
            for p in shapely.get_parts(geom)
            if p.geom_type in ("Polygon", "MultiPolygon")
        ]
        wards.at[i, "geometry"] = shapely.union_all(parts)
    if not wards.is_valid.all() or (wards.area <= 0).any():
        raise ValueError("Unusable polygon after repair")
    wards["area_km2"] = wards.area / 1_000_000
    stats = describe(wards.area_km2)
    wards["area_flag"] = ~wards.area_km2.between(stats["lower"], stats["upper"])
    # Each candidate pair appears twice in a self-query. Drop self and reverse pairs.
    left, right = wards.sindex.query(wards.geometry, predicate="intersects")
    pairs = []
    for i, j in zip(left, right, strict=True):
        if i < j:
            area = wards.geometry.iloc[i].intersection(wards.geometry.iloc[j]).area
            if area > 0:
                pairs.append((int(wards.WARD[i]), int(wards.WARD[j]), area))
    stats.update(
        missing=sorted(set(range(1, 145)) - set(wards.WARD)),
        duplicates=0,
        invalid=int(wards.invalid_source.sum()),
        invalid_ids=wards.WARD[wards.invalid_source].tolist(),
        repair_checks=int(repair.sum()),
        flagged=sorted(wards.WARD[wards.area_flag].tolist()),
        pair_count=len(pairs),
        pairs_over_1m2=sum(v > 1 for _, _, v in pairs),
        largest_intersection=max(pairs, key=lambda x: x[2], default=None),
        sum_km2=wards.area_km2.sum(),
        union_km2=wards.geometry.union_all().area / 1e6,
        min_ward=int(wards.loc[wards.area_km2.idxmin(), "WARD"]),
        max_ward=int(wards.loc[wards.area_km2.idxmax(), "WARD"]),
    )
    return wards, stats, pairs
