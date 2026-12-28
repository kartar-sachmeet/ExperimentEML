// Unified Dual-Mode R3 Sheet | Flat Zero-Multiplier Processing Element.
//
// Bit-exact hardware realization of QuarterWaveExp2LUT(lut_arch="decomposed_logtrig")
// and R3Tile in experiments/r3_complex_log8/formats.py.
//
// Modes:
//   mode == 2'd0 (Mode 0 - Dual Real Log8):
//     Executes 2 independent Real Log8 MACs/cycle using both 1D Exp2_64 lanes:
//       Lane 0: a[7:0]  = {sign_x0, mag7_x0}, b[7:0]  = {sign_w0, mag7_w0} -> acc_re
//       Lane 1: a[15:8] = {sign_x1, mag7_x1}, b[15:8] = {sign_w1, mag7_w1} -> acc_im
//     LogTrig33 input is operand-isolated to 0 (zero dynamic switching in Mode 0).
//
//   mode == 2'd1 (Mode 1 - Complex CLog8 (u8, theta8)):
//     Zero-multiplier Sheet product + Factored Octant LogTrig33 + Dual 1D Exp2_64:
//       a = {u_a[7:0], theta_a[7:0]}, b = {u_b[7:0], theta_b[7:0]}
//       op_sel[0]: 0 = a * b (theta_a + theta_b), 1 = a * conj(b) (theta_a - theta_b)
//       op_sel[1]: 0 = 1/16-octave fine subdiv=16, 1 = 1/8-octave wide subdiv=8
//       Accumulates signed Flat (term_re, term_im) into (acc_re, acc_im).
//
//   mode == 2'd2 (Mode 2 - Polar RoPE & Riemann-Sheet Unary Transcendentals):
//     Zero-multiplier Sheet operations emitted on (sheet_out, sheet_floor_out):
//       op_sel == 2'd0: Polar RoPE (u_a==0 ? 0 : u_a, u_a==0 ? 0 : theta_a + b[7:0])
//                       with floor carry out = signed(b[15:8]) + carry
//       op_sel == 2'd1: inv   (-signed(u_a), -signed({b[7:0], theta_a}))
//       op_sel == 2'd2: sqrt  (signed(u_a) >>> 1, signed({b[7:0], theta_a}) >>> 1)
//       op_sel == 2'd3: rsqrt (-(signed(u_a) >>> 1), -(signed({b[7:0], theta_a}) >>> 1))
//
// Synthesizes with ZERO hardware multipliers (Yosys: select -assert-none t:$mul t:$macc).

module pe_r3_unified #(
    parameter int FRAC_BITS  = 10,
    parameter int ACC_WIDTH  = (FRAC_BITS == 10) ? 24 : 32,
    parameter bit REG_INPUTS = 1'b1
) (
    input  wire                         clk,
    input  wire                         rst,
    input  wire                         clear,
    input  wire                         acc_en,
    input  wire [1:0]                   mode,
    input  wire [1:0]                   op_sel,
    input  wire [15:0]                  a,
    input  wire [15:0]                  b,
    output logic signed [ACC_WIDTH-1:0] acc_re,
    output logic signed [ACC_WIDTH-1:0] acc_im,
    output logic [15:0]                 sheet_out,
    output logic signed [7:0]           sheet_floor_out
);

    localparam int EXP_BITS = FRAC_BITS + 1;

    initial begin
        if (FRAC_BITS != 10 && FRAC_BITS != 14) begin
            $error("pe_r3_unified supports FRAC_BITS=10 (Q10) or FRAC_BITS=14 (Q14)");
        end
    end

    // -------------------------------------------------------------------------
    // Optional Stage-0 Input Registers (matched 1:1 with pe_int8_complex)
    // -------------------------------------------------------------------------
    logic        clear_s;
    logic        acc_en_s;
    logic [1:0]  mode_s;
    logic [1:0]  op_sel_s;
    logic [15:0] a_s;
    logic [15:0] b_s;

    generate
        if (REG_INPUTS) begin : gen_input_regs
            always_ff @(posedge clk) begin
                if (rst) begin
                    clear_s  <= 1'b0;
                    acc_en_s <= 1'b0;
                    mode_s   <= 2'd0;
                    op_sel_s <= 2'd0;
                    a_s      <= 16'd0;
                    b_s      <= 16'd0;
                end else begin
                    clear_s  <= clear;
                    acc_en_s <= acc_en;
                    mode_s   <= mode;
                    op_sel_s <= op_sel;
                    a_s      <= a;
                    b_s      <= b;
                end
            end
        end else begin : gen_direct_inputs
            assign clear_s  = clear;
            assign acc_en_s = acc_en;
            assign mode_s   = mode;
            assign op_sel_s = op_sel;
            assign a_s      = a;
            assign b_s      = b;
        end
    endgenerate

    // -------------------------------------------------------------------------
    // Sheet Stage: Shared Zero-Multiplier Log-Magnitude & Modular Phase Adders
    // -------------------------------------------------------------------------
    wire is_mode0 = (mode_s == 2'd0);
    wire is_mode1 = (mode_s == 2'd1);
    wire is_mode2 = (mode_s == 2'd2);

    // Upper-byte 9b adder shared between Mode 1 u_sum (u_a + u_b - 2)
    // and Mode 0 Lane 1 (x1[6:0] + w1[6:0] - 2):
    wire [7:0] ua_hi_in = is_mode1 ? a_s[15:8] : {1'b0, a_s[14:8]};
    wire [7:0] ub_hi_in = is_mode1 ? b_s[15:8] : {1'b0, b_s[14:8]};
    wire [8:0] k_hi     = {1'b0, ua_hi_in} + {1'b0, ub_hi_in} - 9'd2;

    // Mode 0 Lane 0 8b log-magnitude adder (x0[6:0] + w0[6:0] - 2):
    wire [7:0] k_lo_m0  = {1'b0, a_s[6:0]} + {1'b0, b_s[6:0]} - 8'd2;

    // Nonzero sentinel checks:
    wire nz0_m0 = (a_s[6:0]  != 7'd0) && (b_s[6:0]  != 7'd0);
    wire nz1_m0 = (a_s[14:8] != 7'd0) && (b_s[14:8] != 7'd0);
    wire nz_m1  = (a_s[15:8] != 8'd0) && (b_s[15:8] != 8'd0);

    // Shared 8b modular phase add/sub for Mode 1 (theta_a +/- theta_b) and Mode 2 Polar RoPE:
    wire       conj_m1     = is_mode1 && op_sel_s[0];
    wire [7:0] th_b_xor    = b_s[7:0] ^ {8{conj_m1}};
    wire [8:0] theta_raw   = {1'b0, a_s[7:0]} + {1'b0, th_b_xor} + 9'(conj_m1);
    wire [7:0] theta_sum   = theta_raw[7:0];
    wire       theta_carry = theta_raw[8];

    // -------------------------------------------------------------------------
    // Factored Octant LogTrig33 ROM (33 x 16b logical: 6b cos + 9b sin + zero flag)
    // Operand-isolated to 0 whenever !is_mode1 so Mode 0 / Mode 2 incur 0 toggles.
    // -------------------------------------------------------------------------
    wire [7:0] th_m1     = (is_mode1 && nz_m1) ? theta_sum : 8'd0;
    wire [1:0] quad      = th_m1[7:6];
    wire [5:0] rem       = th_m1[5:0];
    wire       upper_oct = rem[5] && (|rem[4:0]); // rem > 32 in 0..63
    wire [4:0] rem_neg5  = (~rem[4:0]) + 5'd1;    // (64 - rem)[4:0] for rem in 33..63
    wire [5:0] oct_m     = upper_oct ? {1'b0, rem_neg5} : rem; // in [0..32]
    wire       odd_q     = quad[0];
    wire       swap_cs   = odd_q ? (~rem[5]) : upper_oct;      // rem < 32 is ~rem[5]
    wire       sin_zero  = (oct_m == 6'd0);

    logic [5:0] atten_cos64;
    logic [8:0] atten_sin64;

    always_comb begin
        case (oct_m)
            6'd0:  begin atten_cos64 = 6'd0;  atten_sin64 = 9'd0;   end
            6'd1:  begin atten_cos64 = 6'd0;  atten_sin64 = 9'd342; end
            6'd2:  begin atten_cos64 = 6'd0;  atten_sin64 = 9'd278; end
            6'd3:  begin atten_cos64 = 6'd0;  atten_sin64 = 9'd241; end
            6'd4:  begin atten_cos64 = 6'd0;  atten_sin64 = 9'd214; end
            6'd5:  begin atten_cos64 = 6'd1;  atten_sin64 = 9'd194; end
            6'd6:  begin atten_cos64 = 6'd1;  atten_sin64 = 9'd177; end
            6'd7:  begin atten_cos64 = 6'd1;  atten_sin64 = 9'd163; end
            6'd8:  begin atten_cos64 = 6'd2;  atten_sin64 = 9'd151; end
            6'd9:  begin atten_cos64 = 6'd2;  atten_sin64 = 9'd140; end
            6'd10: begin atten_cos64 = 6'd3;  atten_sin64 = 9'd131; end
            6'd11: begin atten_cos64 = 6'd3;  atten_sin64 = 9'd122; end
            6'd12: begin atten_cos64 = 6'd4;  atten_sin64 = 9'd114; end
            6'd13: begin atten_cos64 = 6'd5;  atten_sin64 = 9'd107; end
            6'd14: begin atten_cos64 = 6'd6;  atten_sin64 = 9'd100; end
            6'd15: begin atten_cos64 = 6'd6;  atten_sin64 = 9'd94;  end
            6'd16: begin atten_cos64 = 6'd7;  atten_sin64 = 9'd89;  end
            6'd17: begin atten_cos64 = 6'd8;  atten_sin64 = 9'd83;  end
            6'd18: begin atten_cos64 = 6'd9;  atten_sin64 = 9'd78;  end
            6'd19: begin atten_cos64 = 6'd10; atten_sin64 = 9'd74;  end
            6'd20: begin atten_cos64 = 6'd12; atten_sin64 = 9'd69;  end
            6'd21: begin atten_cos64 = 6'd13; atten_sin64 = 9'd65;  end
            6'd22: begin atten_cos64 = 6'd14; atten_sin64 = 9'd61;  end
            6'd23: begin atten_cos64 = 6'd16; atten_sin64 = 9'd58;  end
            6'd24: begin atten_cos64 = 6'd17; atten_sin64 = 9'd54;  end
            6'd25: begin atten_cos64 = 6'd19; atten_sin64 = 9'd51;  end
            6'd26: begin atten_cos64 = 6'd20; atten_sin64 = 9'd48;  end
            6'd27: begin atten_cos64 = 6'd22; atten_sin64 = 9'd45;  end
            6'd28: begin atten_cos64 = 6'd24; atten_sin64 = 9'd42;  end
            6'd29: begin atten_cos64 = 6'd26; atten_sin64 = 9'd39;  end
            6'd30: begin atten_cos64 = 6'd28; atten_sin64 = 9'd37;  end
            6'd31: begin atten_cos64 = 6'd30; atten_sin64 = 9'd34;  end
            6'd32: begin atten_cos64 = 6'd32; atten_sin64 = 9'd32;  end
            default: begin atten_cos64 = 6'd0; atten_sin64 = 9'd0; end
        endcase
    end

    // Octant swap before dual 11b log-attenuation adders.
    // Because k64_base[1:0] == 2'b00 identically (k<<2 for subdiv=16, k<<3 for subdiv=8),
    // low 2 bits require zero adder gates and upper 11 bits [12:2] use exact 11b adders.
    wire [8:0]  atten_re  = swap_cs ? atten_sin64 : {3'b000, atten_cos64};
    wire [8:0]  atten_im  = swap_cs ? {3'b000, atten_cos64} : atten_sin64;
    wire [10:0] k64_hi_m1 = nz_m1 ? (op_sel_s[1] ? {1'b0, k_hi, 1'b0} : {2'b00, k_hi}) : 11'd0;

    wire [10:0] k_re_hi   = k64_hi_m1 + {4'd0, atten_re[8:2]};
    wire [10:0] k_im_hi   = k64_hi_m1 + {4'd0, atten_im[8:2]};
    wire [12:0] k_re_m1   = {k_re_hi, atten_re[1:0]};
    wire [12:0] k_im_m1   = {k_im_hi, atten_im[1:0]};

    // -------------------------------------------------------------------------
    // Dual 1D Exp2_64 ROMs + Barrel Right-Shifters + 2's-Complement Negators
    // 100% utilized in BOTH Mode 0 (2 Real Log8 lanes) and Mode 1 (Re / Im).
    // -------------------------------------------------------------------------
    wire [5:0] exp_idx0 = is_mode0 ? (nz0_m0 ? {k_lo_m0[2:0], 3'b000} : 6'd0)
                        : is_mode1 ? k_re_m1[5:0]
                        : 6'd0;
    wire [5:0] exp_idx1 = is_mode0 ? (nz1_m0 ? {k_hi[2:0], 3'b000} : 6'd0)
                        : is_mode1 ? k_im_m1[5:0]
                        : 6'd0;

    wire [6:0] sh0      = is_mode0 ? {2'b00, k_lo_m0[7:3]} : k_re_m1[12:6];
    wire [6:0] sh1      = is_mode0 ? {2'b00, k_hi[7:3]}    : k_im_m1[12:6];

    wire       zero0    = is_mode0 ? (!nz0_m0)
                        : is_mode1 ? ((!nz_m1) || (swap_cs && sin_zero))
                        : 1'b1;
    wire       zero1    = is_mode0 ? (!nz1_m0)
                        : is_mode1 ? ((!nz_m1) || ((!swap_cs) && sin_zero))
                        : 1'b1;

    wire       neg0     = is_mode0 ? (a_s[7]  ^ b_s[7])  : (th_m1[7] ^ th_m1[6]);
    wire       neg1     = is_mode0 ? (a_s[15] ^ b_s[15]) : th_m1[7];

    function automatic [EXP_BITS-1:0] exp2_64_rom(input [5:0] idx);
        if (FRAC_BITS == 10) begin
            case (idx)
                6'd0:  exp2_64_rom = 11'd1024; 6'd1:  exp2_64_rom = 11'd1013;
                6'd2:  exp2_64_rom = 11'd1002; 6'd3:  exp2_64_rom = 11'd991;
                6'd4:  exp2_64_rom = 11'd981;  6'd5:  exp2_64_rom = 11'd970;
                6'd6:  exp2_64_rom = 11'd960;  6'd7:  exp2_64_rom = 11'd949;
                6'd8:  exp2_64_rom = 11'd939;  6'd9:  exp2_64_rom = 11'd929;
                6'd10: exp2_64_rom = 11'd919;  6'd11: exp2_64_rom = 11'd909;
                6'd12: exp2_64_rom = 11'd899;  6'd13: exp2_64_rom = 11'd890;
                6'd14: exp2_64_rom = 11'd880;  6'd15: exp2_64_rom = 11'd870;
                6'd16: exp2_64_rom = 11'd861;  6'd17: exp2_64_rom = 11'd852;
                6'd18: exp2_64_rom = 11'd843;  6'd19: exp2_64_rom = 11'd834;
                6'd20: exp2_64_rom = 11'd825;  6'd21: exp2_64_rom = 11'd816;
                6'd22: exp2_64_rom = 11'd807;  6'd23: exp2_64_rom = 11'd798;
                6'd24: exp2_64_rom = 11'd790;  6'd25: exp2_64_rom = 11'd781;
                6'd26: exp2_64_rom = 11'd773;  6'd27: exp2_64_rom = 11'd764;
                6'd28: exp2_64_rom = 11'd756;  6'd29: exp2_64_rom = 11'd748;
                6'd30: exp2_64_rom = 11'd740;  6'd31: exp2_64_rom = 11'd732;
                6'd32: exp2_64_rom = 11'd724;  6'd33: exp2_64_rom = 11'd716;
                6'd34: exp2_64_rom = 11'd709;  6'd35: exp2_64_rom = 11'd701;
                6'd36: exp2_64_rom = 11'd693;  6'd37: exp2_64_rom = 11'd686;
                6'd38: exp2_64_rom = 11'd679;  6'd39: exp2_64_rom = 11'd671;
                6'd40: exp2_64_rom = 11'd664;  6'd41: exp2_64_rom = 11'd657;
                6'd42: exp2_64_rom = 11'd650;  6'd43: exp2_64_rom = 11'd643;
                6'd44: exp2_64_rom = 11'd636;  6'd45: exp2_64_rom = 11'd629;
                6'd46: exp2_64_rom = 11'd622;  6'd47: exp2_64_rom = 11'd616;
                6'd48: exp2_64_rom = 11'd609;  6'd49: exp2_64_rom = 11'd602;
                6'd50: exp2_64_rom = 11'd596;  6'd51: exp2_64_rom = 11'd589;
                6'd52: exp2_64_rom = 11'd583;  6'd53: exp2_64_rom = 11'd577;
                6'd54: exp2_64_rom = 11'd571;  6'd55: exp2_64_rom = 11'd564;
                6'd56: exp2_64_rom = 11'd558;  6'd57: exp2_64_rom = 11'd552;
                6'd58: exp2_64_rom = 11'd546;  6'd59: exp2_64_rom = 11'd540;
                6'd60: exp2_64_rom = 11'd535;  6'd61: exp2_64_rom = 11'd529;
                6'd62: exp2_64_rom = 11'd523;  6'd63: exp2_64_rom = 11'd518;
            endcase
        end else begin
            case (idx)
                6'd0:  exp2_64_rom = 15'd16384; 6'd1:  exp2_64_rom = 15'd16208;
                6'd2:  exp2_64_rom = 15'd16033; 6'd3:  exp2_64_rom = 15'd15860;
                6'd4:  exp2_64_rom = 15'd15689; 6'd5:  exp2_64_rom = 15'd15520;
                6'd6:  exp2_64_rom = 15'd15353; 6'd7:  exp2_64_rom = 15'd15188;
                6'd8:  exp2_64_rom = 15'd15024; 6'd9:  exp2_64_rom = 15'd14862;
                6'd10: exp2_64_rom = 15'd14702; 6'd11: exp2_64_rom = 15'd14544;
                6'd12: exp2_64_rom = 15'd14387; 6'd13: exp2_64_rom = 15'd14232;
                6'd14: exp2_64_rom = 15'd14079; 6'd15: exp2_64_rom = 15'd13927;
                6'd16: exp2_64_rom = 15'd13777; 6'd17: exp2_64_rom = 15'd13629;
                6'd18: exp2_64_rom = 15'd13482; 6'd19: exp2_64_rom = 15'd13337;
                6'd20: exp2_64_rom = 15'd13193; 6'd21: exp2_64_rom = 15'd13051;
                6'd22: exp2_64_rom = 15'd12910; 6'd23: exp2_64_rom = 15'd12771;
                6'd24: exp2_64_rom = 15'd12634; 6'd25: exp2_64_rom = 15'd12498;
                6'd26: exp2_64_rom = 15'd12363; 6'd27: exp2_64_rom = 15'd12230;
                6'd28: exp2_64_rom = 15'd12098; 6'd29: exp2_64_rom = 15'd11968;
                6'd30: exp2_64_rom = 15'd11839; 6'd31: exp2_64_rom = 15'd11711;
                6'd32: exp2_64_rom = 15'd11585; 6'd33: exp2_64_rom = 15'd11460;
                6'd34: exp2_64_rom = 15'd11337; 6'd35: exp2_64_rom = 15'd11215;
                6'd36: exp2_64_rom = 15'd11094; 6'd37: exp2_64_rom = 15'd10975;
                6'd38: exp2_64_rom = 15'd10856; 6'd39: exp2_64_rom = 15'd10739;
                6'd40: exp2_64_rom = 15'd10624; 6'd41: exp2_64_rom = 15'd10509;
                6'd42: exp2_64_rom = 15'd10396; 6'd43: exp2_64_rom = 15'd10284;
                6'd44: exp2_64_rom = 15'd10173; 6'd45: exp2_64_rom = 15'd10064;
                6'd46: exp2_64_rom = 15'd9955;  6'd47: exp2_64_rom = 15'd9848;
                6'd48: exp2_64_rom = 15'd9742;  6'd49: exp2_64_rom = 15'd9637;
                6'd50: exp2_64_rom = 15'd9533;  6'd51: exp2_64_rom = 15'd9431;
                6'd52: exp2_64_rom = 15'd9329;  6'd53: exp2_64_rom = 15'd9228;
                6'd54: exp2_64_rom = 15'd9129;  6'd55: exp2_64_rom = 15'd9031;
                6'd56: exp2_64_rom = 15'd8933;  6'd57: exp2_64_rom = 15'd8837;
                6'd58: exp2_64_rom = 15'd8742;  6'd59: exp2_64_rom = 15'd8648;
                6'd60: exp2_64_rom = 15'd8555;  6'd61: exp2_64_rom = 15'd8463;
                6'd62: exp2_64_rom = 15'd8371;  6'd63: exp2_64_rom = 15'd8281;
            endcase
        end
    endfunction

    wire [EXP_BITS-1:0] exp_raw0 = exp2_64_rom(exp_idx0);
    wire [EXP_BITS-1:0] exp_raw1 = exp2_64_rom(exp_idx1);

    wire [EXP_BITS-1:0] mag0 = (zero0 || (sh0 > 7'(FRAC_BITS))) ? '0 : (exp_raw0 >> sh0[3:0]);
    wire [EXP_BITS-1:0] mag1 = (zero1 || (sh1 > 7'(FRAC_BITS))) ? '0 : (exp_raw1 >> sh1[3:0]);

    // Single-carry-chain signed-magnitude accumulation:
    //   acc_base +/- {0, mag} == acc_base + {{PAD{neg}}, mag ^ {EXP_BITS{neg}}} + neg
    wire [ACC_WIDTH-1:0] acc_base0 = clear_s ? '0 : unsigned'(acc_re);
    wire [ACC_WIDTH-1:0] acc_base1 = clear_s ? '0 : unsigned'(acc_im);
    wire [ACC_WIDTH-1:0] addend0   = {{(ACC_WIDTH - EXP_BITS){neg0}}, (mag0 ^ {EXP_BITS{neg0}})};
    wire [ACC_WIDTH-1:0] addend1   = {{(ACC_WIDTH - EXP_BITS){neg1}}, (mag1 ^ {EXP_BITS{neg1}})};
    wire signed [ACC_WIDTH-1:0] next_acc_re = signed'(acc_base0 + addend0 + ACC_WIDTH'(neg0));
    wire signed [ACC_WIDTH-1:0] next_acc_im = signed'(acc_base1 + addend1 + ACC_WIDTH'(neg1));

    // -------------------------------------------------------------------------
    // Mode 2: Zero-Multiplier Polar RoPE & Riemann-Sheet Unary Transcendentals
    // Operand-isolated to 0 when !is_mode2.
    //   op_sel == 2'd1 (inv):   shift=0, neg=1
    //   op_sel == 2'd2 (sqrt):  shift=1, neg=0
    //   op_sel == 2'd3 (rsqrt): shift=1, neg=1
    // -------------------------------------------------------------------------
    wire signed [7:0]  m2_u_in  = is_mode2 ? signed'(a_s[15:8]) : 8'sd0;
    wire signed [15:0] m2_th_in = is_mode2 ? signed'({b_s[7:0], a_s[7:0]}) : 16'sd0;
    wire signed [7:0]  m2_u_sh  = op_sel_s[1] ? (m2_u_in  >>> 1) : m2_u_in;
    wire signed [15:0] m2_t_sh  = op_sel_s[1] ? (m2_th_in >>> 1) : m2_th_in;
    wire               m2_neg   = is_mode2 && op_sel_s[0];
    wire [7:0]         m2_u_out  = (unsigned'(m2_u_sh) ^ {8{m2_neg}}) + 8'(m2_neg);
    wire [15:0]        m2_t_out  = (unsigned'(m2_t_sh) ^ {16{m2_neg}}) + 16'(m2_neg);
    wire [7:0]         m2_th_lo  = m2_t_out[7:0];
    wire signed [7:0]  m2_fl_hi  = signed'(m2_t_out[15:8]);
    wire [7:0]         a_u_byte  = a_s[15:8];

    wire               rope_nz    = (a_u_byte != 8'd0);
    wire signed [7:0]  rope_floor = (is_mode2 && !(|op_sel_s) && rope_nz)
                                  ? (signed'(b_s[15:8]) + signed'({7'd0, theta_carry}))
                                  : 8'sd0;

    always_comb begin
        if (!is_mode2) begin
            sheet_out       = 16'd0;
            sheet_floor_out = 8'sd0;
        end else if (op_sel_s == 2'd0) begin
            sheet_out       = rope_nz ? {a_u_byte, theta_sum} : 16'd0;
            sheet_floor_out = rope_floor;
        end else begin
            sheet_out       = {m2_u_out, m2_th_lo};
            sheet_floor_out = m2_fl_hi;
        end
    end

    // -------------------------------------------------------------------------
    // Flat Stage: Dual Signed Accumulators (acc_re, acc_im)
    // -------------------------------------------------------------------------
    wire mac_active = acc_en_s && (is_mode0 || is_mode1);

    always_ff @(posedge clk) begin
        if (rst) begin
            acc_re <= '0;
            acc_im <= '0;
        end else if (mac_active) begin
            acc_re <= next_acc_re;
            acc_im <= next_acc_im;
        end else if (clear_s) begin
            acc_re <= '0;
            acc_im <= '0;
        end
    end

endmodule
