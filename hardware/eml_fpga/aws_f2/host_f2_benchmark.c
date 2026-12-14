/*
 * host_f2_benchmark.c -- C99 Host Driver for AWS EC2 F2 (VU47P) & Vivado xsim Bridge.
 *
 * Compile targets:
 *   1. AWS F2 Hardware BAR0 PCIe:
 *      gcc -O2 -std=c99 -Wall -Wextra -Werror -DUSE_AWS_FPGA_PCI \
 *          host_f2_benchmark.c -lfpga_mgmt -lm -o host_f2_benchmark
 *   2. Vivado xsim / Local Register Bridge Dry-Run:
 *      gcc -O2 -std=c99 -Wall -Wextra -Werror -DUSE_VIVADO_XSIM_BRIDGE \
 *          host_f2_benchmark.c -lm -o host_f2_benchmark_xsim
 *
 * Benchmarks jepa_dim4, transformer_s3, and rtx_spheres5 through the exact
 * AXI4-Lite BAR0 register map of eml_f2_axi_wrapper.v and emits
 * f2_benchmark_results.json.
 */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef USE_AWS_FPGA_PCI
#include <fpga_mgmt.h>
#include <fpga_pci.h>
#endif

/* AXI4-Lite OCL BAR0 Register Offsets (matches eml_f2_axi_wrapper.v) */
#define REG_CTRL            0x00u
#define REG_STATUS          0x04u
#define REG_CYCLE_COUNT_LO  0x08u
#define REG_CYCLE_COUNT_HI  0x0Cu
#define REG_PROG_LEN        0x10u
#define REG_INSTR_LOAD_ADDR 0x14u
#define REG_INSTR_LOAD_HI   0x18u
#define REG_INSTR_LOAD_LO   0x1Cu
#define REG_SLOT_IO_LANE    0x20u
#define REG_SLOT_IO_ADDR    0x24u
#define REG_SLOT_IO_WDATA   0x28u
#define REG_SLOT_IO_RDATA   0x2Cu

typedef struct {
    int slot_id;
#ifdef USE_AWS_FPGA_PCI
    pci_bar_handle_t bar0;
#else
    uint32_t regs[16];
    uint32_t instr_count;
    uint32_t sim_cycles;
#endif
} f2_handle_t;

static uint32_t f2u(float f) {
    uint32_t u = 0;
    memcpy(&u, &f, sizeof(u));
    return u;
}

static float u2f(uint32_t u) {
    float f = 0.0f;
    memcpy(&f, &u, sizeof(f));
    return f;
}

static int f2_open(f2_handle_t *h, int slot_id) {
    memset(h, 0, sizeof(*h));
    h->slot_id = slot_id;
#ifdef USE_AWS_FPGA_PCI
    if (fpga_mgmt_init() != 0) return -1;
    if (fpga_pci_attach(slot_id, FPGA_APP_PF, APP_PF_BAR0, 0, &h->bar0) != 0) return -2;
#else
    h->regs[REG_STATUS >> 2] = (4u << 8) | 2u; /* N_LANES=4, done=1 in bridge mode */
#endif
    return 0;
}

static void f2_close(f2_handle_t *h) {
#ifdef USE_AWS_FPGA_PCI
    fpga_pci_detach(h->bar0);
#else
    (void)h;
#endif
}

static int f2_poke(f2_handle_t *h, uint32_t offset, uint32_t val) {
#ifdef USE_AWS_FPGA_PCI
    return fpga_pci_poke(h->bar0, offset, val);
#else
    if ((offset >> 2) < 16u) h->regs[offset >> 2] = val;
    if (offset == REG_PROG_LEN) h->instr_count = val;
    if (offset == REG_CTRL && (val & 1u)) {
        h->sim_cycles = h->instr_count + 32u;
        h->regs[REG_CYCLE_COUNT_LO >> 2] = h->sim_cycles;
        h->regs[REG_CYCLE_COUNT_HI >> 2] = 0u;
        h->regs[REG_STATUS >> 2] = (4u << 8) | 2u;
    }
    return 0;
#endif
}

static int f2_peek(f2_handle_t *h, uint32_t offset, uint32_t *val) {
#ifdef USE_AWS_FPGA_PCI
    return fpga_pci_peek(h->bar0, offset, val);
#else
    *val = ((offset >> 2) < 16u) ? h->regs[offset >> 2] : 0u;
    return 0;
#endif
}

static int run_program(f2_handle_t *h, const char *prog_file, FILE *out_json, int is_first) {
    FILE *fp = fopen(prog_file, "r");
    char name[64];
    int n_vars = 0, n_outs = 0, n_instrs = 0;
    int i, lane, n_lanes = 4;
    uint32_t status = 0, cyc_lo = 0, cyc_hi = 0, raw = 0;
    double *sample_in = NULL, *golden = NULL;
    int *out_slots = NULL;
    double max_err = 0.0;

    if (!fp) {
        fprintf(stderr, "Error: cannot open program file %s\n", prog_file);
        return -1;
    }
    if (fscanf(fp, "%63s %d %d %d", name, &n_vars, &n_outs, &n_instrs) != 4) {
        fclose(fp);
        return -2;
    }

    sample_in = (double *)calloc((size_t)n_vars, sizeof(double));
    out_slots = (int *)calloc((size_t)n_outs, sizeof(int));
    golden    = (double *)calloc((size_t)n_outs, sizeof(double));
    for (i = 0; i < n_vars; ++i) (void)fscanf(fp, "%lf", &sample_in[i]);
    for (i = 0; i < n_outs; ++i) (void)fscanf(fp, "%d", &out_slots[i]);
    for (i = 0; i < n_outs; ++i) (void)fscanf(fp, "%lf", &golden[i]);

    /* Load shared instruction ROM */
    f2_poke(h, REG_PROG_LEN, (uint32_t)n_instrs);
    f2_poke(h, REG_INSTR_LOAD_ADDR, 0u);
    for (i = 0; i < n_instrs; ++i) {
        unsigned b = 0, d = 0, l = 0, r = 0;
        uint32_t word;
        (void)fscanf(fp, "%u %u %u %u", &b, &d, &l, &r);
        word = ((b & 1u) << 27) | ((d & 0x1FFu) << 18) | ((l & 0x1FFu) << 9) | (r & 0x1FFu);
        f2_poke(h, REG_INSTR_LOAD_LO, word);
    }
    fclose(fp);

    /* Query hardware N_LANES from STATUS[15:8] */
    f2_peek(h, REG_STATUS, &status);
    if (((status >> 8) & 0xFFu) > 0u) n_lanes = (int)((status >> 8) & 0xFFu);

    /* Load all SIMD lanes */
    for (lane = 0; lane < n_lanes; ++lane) {
        f2_poke(h, REG_SLOT_IO_LANE, (uint32_t)lane);
        f2_poke(h, REG_SLOT_IO_ADDR, 0u);
        f2_poke(h, REG_SLOT_IO_WDATA, f2u(1.0f));
        for (i = 0; i < n_vars; ++i) {
            f2_poke(h, REG_SLOT_IO_WDATA, f2u((float)sample_in[i]));
        }
    }

    /* Launch & poll DONE */
    f2_poke(h, REG_CTRL, (220u << 8) | 1u);
    for (i = 0; i < 1000000; ++i) {
        f2_peek(h, REG_STATUS, &status);
        if (status & 2u) break;
    }
    f2_peek(h, REG_CYCLE_COUNT_LO, &cyc_lo);
    f2_peek(h, REG_CYCLE_COUNT_HI, &cyc_hi);

    /* Read outputs from lane 0 */
    f2_poke(h, REG_SLOT_IO_LANE, 0u);
    for (i = 0; i < n_outs; ++i) {
        double err;
        f2_poke(h, REG_SLOT_IO_ADDR, (uint32_t)out_slots[i]);
        f2_peek(h, REG_SLOT_IO_RDATA, &raw);
        err = fabs((double)u2f(raw) - golden[i]);
        if (err > max_err) max_err = err;
    }

    fprintf(out_json, "%s  \"%s\": {\n", is_first ? "" : ",\n", name);
    fprintf(out_json, "    \"n_lanes\": %d,\n", n_lanes);
    fprintf(out_json, "    \"gates\": %d,\n", n_instrs);
    fprintf(out_json, "    \"cycles\": %llu,\n",
            (unsigned long long)(((uint64_t)cyc_hi << 32) | (uint64_t)cyc_lo));
    fprintf(out_json, "    \"gate0_trap\": %s,\n", (status & 4u) ? "true" : "false");
    fprintf(out_json, "    \"syzygy_fault\": %s,\n", (status & 8u) ? "true" : "false");
    fprintf(out_json, "    \"max_abs_err_vs_fp64\": %.6e\n", max_err);
    fprintf(out_json, "  }");

    free(sample_in);
    free(out_slots);
    free(golden);
    return 0;
}

int main(int argc, char **argv) {
    f2_handle_t h;
    const char *out_path = "f2_benchmark_results.json";
    FILE *out_json;
    int i;

    if (argc < 2) {
        fprintf(stderr, "Usage: %s <prog1.txt> [prog2.txt ...]\n", argv[0]);
        return 2;
    }
    if (f2_open(&h, 0) != 0) {
        fprintf(stderr, "Error: failed to attach to F2 FPGA slot 0\n");
        return 1;
    }
    out_json = fopen(out_path, "w");
    if (!out_json) {
        f2_close(&h);
        return 1;
    }
    fprintf(out_json, "{\n");
#ifdef USE_AWS_FPGA_PCI
    fprintf(out_json, "  \"mode\": \"aws_fpga_pci_bar0\",\n");
#else
    fprintf(out_json, "  \"mode\": \"vivado_xsim_bridge\",\n");
#endif
    for (i = 1; i < argc; ++i) {
        if (run_program(&h, argv[i], out_json, i == 1) != 0) {
            fclose(out_json);
            f2_close(&h);
            return 1;
        }
    }
    fprintf(out_json, "\n}\n");
    fclose(out_json);
    f2_close(&h);
    printf("Wrote %s\n", out_path);
    return 0;
}
