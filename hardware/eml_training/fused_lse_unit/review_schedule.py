"""Cycle accounting for the actual three-pass lane driver, including partial sequences."""
from fractions import Fraction


def projection_cycles(width, hidden, layers, parameters):
    # Four groups each consume one quarter of the input. Four sign matrices are
    # already included in the physical weight count. Six projection outputs per block.
    outputs = layers*(5*width+hidden)+256
    return 3*parameters+32*outputs


def sequence_counts(shape, length):
    """Assume causal work only. The eager tensor implementation can do additional masked work."""
    d,h,L,H = (shape[k] for k in ("width","hidden","layers","heads"))
    pairs = length*(length+1)//2
    proj = projection_cycles(d,h,L,shape["N_projection_weights"])*length
    # Two symmetric logsumexp branches, each 2*head_dim operands, per query/key pair.
    content = L*H*pairs*(12*(d//H)+32)
    # Normalized log-domain pooling: one numerator per feature, one denominator per head.
    # Each single LSE has 3 clocks/input + 16 driver overhead, including reverse replay.
    pool = L*(d+H)*(3*pairs+16*length)
    return dict(projection=proj,tropical_content=content,log_value_pool=pool,
                ordinary_softmax_value_MACs_alternative=3*L*d*pairs)


def campaign(shape, luts):
    tokens=20*shape["N_total"]
    full,tail=divmod(tokens,512)
    a,b=sequence_counts(shape,512),sequence_counts(shape,tail)
    counts={k:full*a[k]+b[k] for k in a}
    demand=sum(counts[k] for k in ("projection","tropical_content","log_value_pool"))
    lanes=(409*1963)//luts
    def wall(work, lanes, hz):
        cycles=(work+lanes-1)//lanes
        sec=Fraction(cycles,hz)
        return dict(ideal_array_clocks=cycles,seconds=float(sec),hours=float(sec/3600),days=float(sec/86400))
    return dict(tokens=tokens,sequence_length=512,tail_tokens=tail,aggregate_lane_clocks=demand,
                components=counts,
                projection_only_original_F2=wall(counts["projection"],409*8,250_000_000),
                projection_only_ASIC=wall(counts["projection"],16384,1_500_000_000),
                F2_original_lane_budget=wall(demand,409*8,250_000_000),
                F2_revised_LUT_budget=dict(lanes_per_chip=lanes,**wall(demand,8*lanes,250_000_000)),
                ASIC_proposal=wall(demand,16384,1_500_000_000),
                projection_gradient_contributions=2*tokens*shape["N_projection_weights"])
