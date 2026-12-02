"""Reproducible teaching calculations for SRAM DCIM macro analysis.

These are arithmetic and scheduling models, not published-chip RTL or PDK results.
"""
from pathlib import Path
import hashlib
import json
import math

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research/macro"


def calculate():
    cases = []

    def add(ident, inputs, equations, outputs, assumptions):
        cases.append(dict(id=ident, evidence_class="self_defined_teaching_model",
                          inputs=inputs, equations=equations, outputs=outputs,
                          assumptions=assumptions))

    a, w = [-3, 5, -8, 7], [6, -2, -1, 3]
    q = [sum(((x & 15) >> b & 1) * y for x, y in zip(a, w)) for b in range(4)]
    stages = [-q[3]]
    for b in [2, 1, 0]:
        stages.append(2 * stages[-1] + q[b])
    dot = sum(x * y for x, y in zip(a, w))
    assert dot == sum(q[b] * (1 << b) for b in range(3)) - 8 * q[3] == stages[-1] == 1
    add("signed_bit_serial", dict(input=a, weights=w, input_bits=4, weight_bits=4),
        ["q_b = sum_i bit_b(x_i) * w_i", "y = q_0 + 2q_1 + 4q_2 - 8q_3",
         "acc = -q_3; acc = 2acc + q_b for b=2,1,0"],
        dict(products=[x*y for x,y in zip(a,w)], bit_plane_sums_lsb_first=q,
             msb_first_accumulators=stages, result=dot, safe_signed_accumulator_bits=10),
        ["Four-bit two's-complement inputs/weights; sign plane is subtracted.",
         "Ten bits cover all four-product sums, not just the displayed result."])

    add("signed_weight_slices", dict(weight=-21, encoded_unsigned=235, slice_bits=4),
        ["w = low_unsigned + 16*high_signed", "if low_unsigned >= 8 and low is reinterpreted as signed INT4, add 1 to high"],
        dict(low_unsigned=11, high_signed=-2, exact_result=11+16*(-2),
             naive_both_signed=-5+16*(-2), corrected_signed_low=-5+16*(-1)),
        ["A teaching decomposition; do not assume a particular paper uses this recoding."])

    r_k, r_n, cycles, f = 16, 16, 8, 200e6
    groups, first_latency = 10, 11
    add("macro_issue_vs_latency", dict(rows=r_k, outputs=r_n, bit_cycles=cycles,
                                       frequency_Hz=f, first_result_latency_cycles=first_latency,
                                       groups=groups),
        ["OP_per_vector = 2*r_k*r_n", "R = 2*r_k*r_n*f/II",
         "C_batch = latency_first + (groups-1)*II"],
        dict(II_cycles=cycles, full_vectors_per_second=f/cycles,
             GOPS=2*r_k*r_n*f/cycles/1e9, batch_cycles=first_latency+(groups-1)*cycles,
             batch_latency_ns=(first_latency+(groups-1)*cycles)/f*1e9),
        ["One complete INT8 vector every eight clocks; a three-clock pipeline drain is assumed.",
         "No weights, feeder, output, or repair stalls; one MAC is counted as two OP."])

    M, K, N, B = 8, 128, 32, 8
    tiles = math.ceil(K/r_k)*math.ceil(N/r_n)
    w_tile_B = r_k*r_n*B//8
    write_B_per_cycle = 8
    load_per_tile = math.ceil(w_tile_B/write_B_per_cycle)
    compute_per_tile = M*cycles
    add("macro_residency_and_ports", dict(M=M, K=K, N=N, input_bits=B, weight_bits=B,
                                          rows=r_k, outputs=r_n, bit_cycles=cycles,
                                          write_bytes_per_cycle=write_B_per_cycle),
        ["tiles = ceil(K/r_k)*ceil(N/r_n)", "C_compute = tiles*M*II",
         "C_load = tiles*ceil(tile_weight_bytes/write_B_per_cycle)",
         "C_overlap = load_per_tile + compute_per_tile + (tiles-1)*max(load_per_tile,compute_per_tile)"],
        dict(tiles=tiles, tile_weight_bytes=w_tile_B, unique_weight_bytes=K*N,
             total_weight_load_cycles=tiles*load_per_tile,
             total_compute_cycles=tiles*compute_per_tile,
             serialized_cold_cycles=tiles*(load_per_tile+compute_per_tile),
             ideal_double_buffer_cycles=load_per_tile+compute_per_tile+(tiles-1)*max(load_per_tile,compute_per_tile),
             one_vector_per_tile_overlap_cycles=load_per_tile+cycles+(tiles-1)*max(load_per_tile,cycles),
             minimum_vectors_to_hide_next_weight_tile=math.ceil(load_per_tile/cycles),
             input_ingress_bytes=tiles*M*r_k,
             partial_sum_state_bytes=M*N*4),
        ["A single 16x16 macro handles one weight tile at a time; all dimensions divide exactly.",
         "Double buffering means two physical weight slots or banks with independent access.",
         "Input vectors and 32-bit partial sums can be supplied/consumed without blocking.",
         "No pipeline start/drain or final conversion is included; these are lower-bound schedules."])

    add("bitcell_capacity_is_not_parallelism", dict(physical_bits=128*1024, weight_bits=8,
                                                    active_rows=32, active_columns=16),
        ["stored_weights = capacity_bits/weight_bits", "selected_weights = active_rows*active_columns"],
        dict(stored_weights=128*1024//8, selected_weights_per_bank=32*16,
             total_capacity_bytes=128*1024//8),
        ["Generic capacity example only; ports and banking determine simultaneous active weights.",
         "It is not valid to turn all stored bits into simultaneous MAC lanes."])

    add("zero_row_and_dynamic_energy", dict(element_zero_probabilities=[.5,.9375], group_size=8,
                                            product_energy_fraction=.4, gated_product_fraction=.5),
        ["P(all-zero row) = s^g for independent elements",
         "E_new/E_old = 1 - product_energy_fraction*gated_product_fraction"],
        dict(all_zero_row_probabilities=[.5**8,.9375**8],
             energy_ratio=.8, same_latency_EE_gain=1/.8),
        ["Independence and fixed non-product energy are explicit assumptions.",
         "Clock gating lowers switching but does not automatically remove issue cycles."])

    add("cache_service_necessary_condition", dict(channels=32, multiplier_capacity_per_cycle=1,
                                                 per_channel_miss_probabilities=[.01,.1]),
        ["E[miss_requests_per_cycle] = channels*p",
         "P(any miss) = 1-(1-p)^channels for independent channels"],
        dict(mean_requests=[32*.01,32*.1], any_miss_probabilities=[1-.99**32,1-.9**32]),
        ["A necessary service-rate comparison, not a prediction of Pro-Cache-CIM measured stalls.",
         "Burst correlation, sharing groups, preload horizon, and backpressure remain unspecified."])

    add("metadata_and_units", dict(weight_data_bits=256, checksum_bits=13, residue_bits=12,
                                    block_elements=32, mantissa_bits=4, shared_exponent_bits=8,
                                    hypothetical_EE_TOPS_per_W=100),
        ["metadata_fraction = (13+12)/256", "block_bits = 32*4+8",
         "pJ_per_OP = 1/EE; pJ_per_MAC = 2/EE when 1MAC=2OP"],
        dict(check_metadata_overhead_percent=25/256*100, shared_block_storage_bits=136,
             shared_block_vs_8bit_saving_percent=(1-136/256)*100,
             pJ_per_OP=.01, pJ_per_MAC=.02, fJ_per_MAC=20),
        ["Metadata numbers match the ETCIM storage example but no new silicon metric is inferred.",
         "The 32-element format and EE=100 are teaching assumptions, not a paper's measured point.",
         "Format storage savings do not establish numerical equivalence; alignment/rounding still matter."])

    # Derive and cross-check all widths in the report's recommended exhaustive small model.
    products = [a*b for a in range(-8,8) for b in range(-8,8)]
    assert (min(products), max(products)) == (-56,64)
    assert min(products)*4 == -224 and max(products)*4 == 256
    add("int4_exact_range", dict(signed_input_bits=4, signed_weight_bits=4, reduction_length=4),
        ["product extrema over all INT4 pairs", "sum extrema are K times scalar extrema"],
        dict(product_min=-56, product_max=64, four_term_min=-224, four_term_max=256,
             minimum_signed_sum_bits=10),
        ["Inputs/weights independently span every signed INT4 value.",
         "Exhaustive scalar enumeration supports the analytical sum bound, not a hardware verification claim."])
    return cases


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    source = ROOT / "reports/文献总台账.json"
    result = dict(title="SRAM DCIM MACRO 教学模型复算", as_of="2026-12-03",
                  scope="可复算的代数、位宽、端口和调度模型；非原芯片RTL/PDK/样片复现",
                  calculator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  catalogue_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                  calculations=calculate())
    target = OUT / "macro_calculation_review.json"
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"output": target.relative_to(ROOT).as_posix(),
                      "calculations": len(result['calculations'])}, ensure_ascii=False))
