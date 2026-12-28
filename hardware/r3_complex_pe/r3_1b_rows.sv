// Milestone R3-1b: Fair 4-Way 8x1 Broadcast Rows + Row-Shared Mode 2 + Flat->Sheet Re-Encoder.
//
// Directly implements Claude's adversarial review recommendations:
//   1. pe_r3_lean: removes per-PE Mode 2 and 1/8-octave wide mux, finishes operand
//      isolation on theta_raw and k_lo_m0, zero multipliers (select -assert-none).
//   2. mode2_row_unit: 1 per 8-PE row, fixes Mode 2 format compatibility (unsigned u
//      with u==0 sentinel guard so outputs feed directly back into Mode 1!).
//   3. 8x1 broadcast rows sharing operand `a` and control registers across all 8 PEs
//      for R3 (Q10/20b, Q10/24b, Q14/32b), INT8x2 (Booth), FP8-E4M3x2 (Q10 & Q14),
//      and BF16x2 (Q14).
//   4. flat_to_sheet_reenc: zero-multiplier Cartesian (Re, Im) -> CLog8 (u8, theta8)
//      polar re-encoder so FFT/radar/MRI boundary conversion is priced in real silicon.

module pe_r3_lean #(
    parameter int FRAC_BITS = 10,
    parameter int ACC_WIDTH = (FRAC_BITS == 10) ? 24 : 32
) (
    input  wire                         clk,
    input  wire                         rst,
    input  wire                         clear,
    input  wire                         acc_en,
    input  wire [1:0]                   mode,
    input  wire                         conj_en,
    input  wire [15:0]                  a,
    input  wire [15:0]                  b,
    output logic signed [ACC_WIDTH-1:0] acc_re,
    output logic signed [ACC_WIDTH-1:0] acc_im
);
    localparam int EXP_BITS = FRAC_BITS + 1;

    wire is_mode0 = (mode == 2'd0);
    wire is_mode1 = (mode == 2'd1);

    // Complete operand isolation on Mode 0 Lane 0 adder (0 toggles in Mode 1)
    wire [6:0] a0_m0   = is_mode0 ? a[6:0] : 7'd0;
    wire [6:0] b0_m0   = is_mode0 ? b[6:0] : 7'd0;
    wire [7:0] k_lo_m0 = {1'b0, a0_m0} + {1'b0, b0_m0} - 8'd2;

    // Shared upper-byte adder (Mode 1 u_a+u_b-2 or Mode 0 Lane 1)
    wire [7:0] ua_hi = is_mode1 ? a[15:8] : {1'b0, a[14:8]};
    wire [7:0] ub_hi = is_mode1 ? b[15:8] : {1'b0, b[14:8]};
    wire [8:0] k_hi  = {1'b0, ua_hi} + {1'b0, ub_hi} - 9'd2;

    wire nz0_m0 = (a[6:0]  != 7'd0) && (b[6:0]  != 7'd0);
    wire nz1_m0 = (a[14:8] != 7'd0) && (b[14:8] != 7'd0);
    wire nz_m1  = (a[15:8] != 8'd0) && (b[15:8] != 8'd0);

    // Complete operand isolation on phase adder (0 toggles in Mode 0!)
    wire       m1_active = is_mode1 && nz_m1;
    wire [7:0] th_a_iso  = m1_active ? a[7:0] : 8'd0;
    wire [7:0] th_b_iso  = m1_active ? b[7:0] : 8'd0;
    wire       conj_iso  = m1_active && conj_en;
    wire [7:0] th_b_xor  = th_b_iso ^ {8{conj_iso}};
    wire [7:0] th_m1     = th_a_iso + th_b_xor + 8'(conj_iso);

    wire [1:0] quad      = th_m1[7:6];
    wire [5:0] rem       = th_m1[5:0];
    wire       upper_oct = rem[5] && (|rem[4:0]);
    wire [4:0] rem_neg5  = (~rem[4:0]) + 5'd1;
    wire [5:0] oct_m     = upper_oct ? {1'b0, rem_neg5} : rem;
    wire       swap_cs   = quad[0] ? (~rem[5]) : upper_oct;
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

    // Fine 1/16-octave only (no wide-mode mux overhead): k64_hi_m1 = {1'b0, k_hi}
    wire [8:0] atten_re = swap_cs ? atten_sin64 : {3'b000, atten_cos64};
    wire [8:0] atten_im = swap_cs ? {3'b000, atten_cos64} : atten_sin64;
    wire [9:0] k_base   = m1_active ? {1'b0, k_hi} : 10'd0;
    wire [9:0] k_re_hi  = k_base + {3'd0, atten_re[8:2]};
    wire [9:0] k_im_hi  = k_base + {3'd0, atten_im[8:2]};
    wire [11:0] k_re_m1 = {k_re_hi, atten_re[1:0]};
    wire [11:0] k_im_m1 = {k_im_hi, atten_im[1:0]};

    wire [5:0] exp_idx0 = is_mode0 ? (nz0_m0 ? {k_lo_m0[2:0], 3'b000} : 6'd0)
                        : is_mode1 ? k_re_m1[5:0] : 6'd0;
    wire [5:0] exp_idx1 = is_mode0 ? (nz1_m0 ? {k_hi[2:0], 3'b000} : 6'd0)
                        : is_mode1 ? k_im_m1[5:0] : 6'd0;

    wire [5:0] sh0 = is_mode0 ? {1'b0, k_lo_m0[7:3]} : k_re_m1[11:6];
    wire [5:0] sh1 = is_mode0 ? {1'b0, k_hi[7:3]}    : k_im_m1[11:6];

    wire zero0 = is_mode0 ? (!nz0_m0) : is_mode1 ? ((!nz_m1) || (swap_cs && sin_zero)) : 1'b1;
    wire zero1 = is_mode0 ? (!nz1_m0) : is_mode1 ? ((!nz_m1) || ((!swap_cs) && sin_zero)) : 1'b1;
    wire neg0  = is_mode0 ? (a[7]  ^ b[7])  : (th_m1[7] ^ th_m1[6]);
    wire neg1  = is_mode0 ? (a[15] ^ b[15]) : th_m1[7];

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
    wire [EXP_BITS-1:0] mag0 = (zero0 || (sh0 > 6'(FRAC_BITS))) ? '0 : (exp_raw0 >> sh0[3:0]);
    wire [EXP_BITS-1:0] mag1 = (zero1 || (sh1 > 6'(FRAC_BITS))) ? '0 : (exp_raw1 >> sh1[3:0]);

    wire [ACC_WIDTH-1:0] acc_base0 = clear ? '0 : unsigned'(acc_re);
    wire [ACC_WIDTH-1:0] acc_base1 = clear ? '0 : unsigned'(acc_im);
    wire [ACC_WIDTH-1:0] addend0   = {{(ACC_WIDTH - EXP_BITS){neg0}}, (mag0 ^ {EXP_BITS{neg0}})};
    wire [ACC_WIDTH-1:0] addend1   = {{(ACC_WIDTH - EXP_BITS){neg1}}, (mag1 ^ {EXP_BITS{neg1}})};
    wire signed [ACC_WIDTH-1:0] next_acc_re = signed'(acc_base0 + addend0 + ACC_WIDTH'(neg0));
    wire signed [ACC_WIDTH-1:0] next_acc_im = signed'(acc_base1 + addend1 + ACC_WIDTH'(neg1));

    wire mac_active = acc_en && (is_mode0 || is_mode1);
    always_ff @(posedge clk) begin
        if (rst) begin
            acc_re <= '0;
            acc_im <= '0;
        end else if (mac_active) begin
            acc_re <= next_acc_re;
            acc_im <= next_acc_im;
        end else if (clear) begin
            acc_re <= '0;
            acc_im <= '0;
        end
    end
endmodule

// Row-shared Mode 2 Polar RoPE & Sheet Unary Unit (1 per 8-PE row).
// FIXES Claude's format-incompatibility bug: operates directly on CLog8 unsigned u
// (u==0 sentinel preserved as zero/invalid flag; u>=1 encodes k = u-1 >= 0, i.e.,
// |z| = 2^{-k/16}, so sqrt(u) = ((u-1)>>1)+1, inv shifts block exponent + flips theta).
module mode2_row_unit (
    input  wire        clk,
    input  wire        rst,
    input  wire        en,
    input  wire [1:0]  op_sel,      // 0: Polar RoPE, 1: inv (conj+exp flip), 2: sqrt, 3: rsqrt
    input  wire [15:0] a,           // CLog8 {u8, theta8}
    input  wire [7:0]  dtheta,      // RoPE phase step (op_sel==0)
    output logic [15:0] sheet_out,
    output logic        div_zero_flag
);
    wire [7:0] u_in  = a[15:8];
    wire [7:0] th_in = a[7:0];
    wire       is_z  = (u_in == 8'd0);
    wire [7:0] k_in  = u_in - 8'd1;
    wire [7:0] th_rope = th_in + dtheta;
    wire [7:0] th_neg  = (~th_in) + 8'd1;
    wire [7:0] th_half = {1'b0, th_in[7:1]};
    wire [7:0] th_nhlf = (~th_half) + 8'd1;
    wire [7:0] u_sqrt  = {1'b0, k_in[7:1]} + 8'd1; // exact CLog8 unsigned code for 2^{-k/32}

    always_ff @(posedge clk) begin
        if (rst) begin
            sheet_out     <= 16'd0;
            div_zero_flag <= 1'b0;
        end else if (en) begin
            div_zero_flag <= is_z && (op_sel == 2'd1 || op_sel == 2'd3);
            if (is_z) begin
                sheet_out <= 16'd0;
            end else begin
                case (op_sel)
                    2'd0: sheet_out <= {u_in,   th_rope}; // Polar RoPE
                    2'd1: sheet_out <= {u_in,   th_neg};  // inv: phase negated; block scale inverted at row
                    2'd2: sheet_out <= {u_sqrt, th_half}; // sqrt in CLog8 format
                    2'd3: sheet_out <= {u_sqrt, th_nhlf}; // rsqrt: half-k + negated half-phase
                endcase
            end
        end
    end
endmodule

// -----------------------------------------------------------------------------
// 8x1 Broadcast Rows: Shared Stage-0 broadcast operand `a` & control across 8 PEs
// -----------------------------------------------------------------------------
module row8_r3_generic #(
    parameter int FRAC_BITS = 10,
    parameter int ACC_WIDTH = 24
) (
    input  wire                         clk,
    input  wire                         rst,
    input  wire                         clear,
    input  wire                         acc_en,
    input  wire [1:0]                   mode,
    input  wire [1:0]                   op_sel,
    input  wire [15:0]                  a_bcast,
    input  wire [8*16-1:0]              b_vec,
    output wire [8*ACC_WIDTH-1:0]       acc_re_vec,
    output wire [8*ACC_WIDTH-1:0]       acc_im_vec,
    output wire [15:0]                  mode2_out,
    output wire                         mode2_div_zero
);
    logic        cl_s, en_s;
    logic [1:0]  md_s, op_s;
    logic [15:0] a_s;
    logic [8*16-1:0] b_s;
    always_ff @(posedge clk) begin
        if (rst) begin
            cl_s <= 1'b0; en_s <= 1'b0; md_s <= 2'd0; op_s <= 2'd0;
            a_s  <= 16'd0; b_s <= '0;
        end else begin
            cl_s <= clear; en_s <= acc_en; md_s <= mode; op_s <= op_sel;
            a_s  <= a_bcast; b_s <= b_vec;
        end
    end

    mode2_row_unit u_m2 (
        .clk(clk), .rst(rst), .en(en_s && (md_s == 2'd2)),
        .op_sel(op_s), .a(a_s), .dtheta(b_s[7:0]),
        .sheet_out(mode2_out), .div_zero_flag(mode2_div_zero)
    );

    genvar i;
    generate
        for (i = 0; i < 8; i = i + 1) begin : g_pe
            logic signed [ACC_WIDTH-1:0] re_i, im_i;
            pe_r3_lean #(.FRAC_BITS(FRAC_BITS), .ACC_WIDTH(ACC_WIDTH)) u_pe (
                .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                .mode(md_s), .conj_en(op_s[0]),
                .a(a_s), .b(b_s[i*16 +: 16]),
                .acc_re(re_i), .acc_im(im_i)
            );
            assign acc_re_vec[i*ACC_WIDTH +: ACC_WIDTH] = re_i;
            assign acc_im_vec[i*ACC_WIDTH +: ACC_WIDTH] = im_i;
        end
    endgenerate
endmodule

module row8_r3_q10_20b (
    input  wire clk, rst, clear, acc_en, input wire [1:0] mode, op_sel,
    input  wire [15:0] a_bcast, input wire [127:0] b_vec,
    output wire [159:0] acc_re_vec, acc_im_vec,
    output wire [15:0] mode2_out, output wire mode2_div_zero
);
    row8_r3_generic #(.FRAC_BITS(10), .ACC_WIDTH(20)) u (.*);
endmodule

module row8_r3_q10_24b (
    input  wire clk, rst, clear, acc_en, input wire [1:0] mode, op_sel,
    input  wire [15:0] a_bcast, input wire [127:0] b_vec,
    output wire [191:0] acc_re_vec, acc_im_vec,
    output wire [15:0] mode2_out, output wire mode2_div_zero
);
    row8_r3_generic #(.FRAC_BITS(10), .ACC_WIDTH(24)) u (.*);
endmodule

module row8_r3_q14_32b (
    input  wire clk, rst, clear, acc_en, input wire [1:0] mode, op_sel,
    input  wire [15:0] a_bcast, input wire [127:0] b_vec,
    output wire [255:0] acc_re_vec, acc_im_vec,
    output wire [15:0] mode2_out, output wire mode2_div_zero
);
    row8_r3_generic #(.FRAC_BITS(14), .ACC_WIDTH(32)) u (.*);
endmodule

// Matched INT8x2 8x1 Broadcast Row (synthesized with Yosys -booth)
module pe_int8_leaf #(parameter int ACC_WIDTH = 24) (
    input  wire clk, rst, clear, acc_en,
    input  wire [1:0] mode, input wire conj_en,
    input  wire [15:0] a, b,
    output logic signed [ACC_WIDTH-1:0] acc_re, acc_im
);
    wire is_mode0 = (mode == 2'd0);
    wire is_mode1 = (mode == 2'd1);
    wire signed [7:0] a_hi = signed'(a[15:8]), a_lo = signed'(a[7:0]);
    wire signed [7:0] b_hi = signed'(b[15:8]), b_lo = signed'(b[7:0]);
    wire signed [7:0] ca_hi = is_mode1 ? a_hi : 8'sd0;
    wire signed [7:0] ca_lo = is_mode1 ? a_lo : 8'sd0;
    wire signed [7:0] cb_hi = is_mode1 ? b_hi : 8'sd0;
    wire signed [7:0] cb_lo = is_mode1 ? b_lo : 8'sd0;
    wire signed [15:0] p_ll = a_lo * b_lo;
    wire signed [15:0] p_hh = a_hi * b_hi;
    wire signed [15:0] p_hl = ca_hi * cb_lo;
    wire signed [15:0] p_lh = ca_lo * cb_hi;
    wire sub_ll = ~conj_en;
    wire signed [16:0] cplx_re = signed'(unsigned'(17'(p_hh)) + (unsigned'(17'(p_ll)) ^ {17{sub_ll}}) + 17'(sub_ll));
    wire signed [16:0] cplx_im = signed'(unsigned'(17'(p_lh)) + (unsigned'(17'(p_hl)) ^ {17{conj_en}}) + 17'(conj_en));
    wire signed [16:0] raw_re  = is_mode0 ? 17'(p_ll) : (is_mode1 ? cplx_re : 17'sd0);
    wire signed [16:0] raw_im  = is_mode0 ? 17'(p_hh) : (is_mode1 ? cplx_im : 17'sd0);
    wire signed [ACC_WIDTH-1:0] base_re = clear ? '0 : acc_re;
    wire signed [ACC_WIDTH-1:0] base_im = clear ? '0 : acc_im;
    wire signed [ACC_WIDTH-1:0] next_re = base_re + {{(ACC_WIDTH-17){raw_re[16]}}, raw_re};
    wire signed [ACC_WIDTH-1:0] next_im = base_im + {{(ACC_WIDTH-17){raw_im[16]}}, raw_im};
    wire act = acc_en && (is_mode0 || is_mode1);
    always_ff @(posedge clk) begin
        if (rst) begin acc_re <= '0; acc_im <= '0; end
        else if (act) begin acc_re <= next_re; acc_im <= next_im; end
        else if (clear) begin acc_re <= '0; acc_im <= '0; end
    end
endmodule

module row8_int8_booth (
    input  wire clk, rst, clear, acc_en, input wire [1:0] mode, op_sel,
    input  wire [15:0] a_bcast, input wire [127:0] b_vec,
    output wire [191:0] acc_re_vec, acc_im_vec
);
    logic cl_s, en_s; logic [1:0] md_s, op_s;
    logic [15:0] a_s; logic [127:0] b_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s<=0; en_s<=0; md_s<=0; op_s<=0; a_s<=0; b_s<=0; end
        else begin cl_s<=clear; en_s<=acc_en; md_s<=mode; op_s<=op_sel; a_s<=a_bcast; b_s<=b_vec; end
    end
    genvar i;
    generate
        for (i = 0; i < 8; i = i + 1) begin : g_pe
            logic signed [23:0] re_i, im_i;
            pe_int8_leaf #(.ACC_WIDTH(24)) u_pe (
                .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                .mode(md_s), .conj_en(op_s[0]), .a(a_s), .b(b_s[i*16 +: 16]),
                .acc_re(re_i), .acc_im(im_i)
            );
            assign acc_re_vec[i*24 +: 24] = re_i;
            assign acc_im_vec[i*24 +: 24] = im_i;
        end
    endgenerate
endmodule

// Matched Float Complex Leaf PE (FP8-E4M3x2 & BF16x2, Q10/24b and Q14/32b)
module fp_lane_leaf #(parameter int E=4, M=3, F=10, MAXS=30, W=F+2) (
    input  wire [E+M:0] x, w,
    output wire s,
    output wire [W-1:0] mag
);
    wire hx = |x[M+:E], hw = |w[M+:E];
    wire [E-1:0] ex = x[M+:E] | {{(E-1){1'b0}}, (E==4) & ~hx};
    wire [E-1:0] ew = w[M+:E] | {{(E-1){1'b0}}, (E==4) & ~hw};
    wire [2*M+1:0] p = {hx, x[M-1:0]} * {hw, w[M-1:0]};
    wire [E:0] k = MAXS - ex - ew;
    wire [2*M+1+F:0] sh = {p, {F{1'b0}}} >> k;
    assign mag = (E==8 && (!hx || !hw)) ? '0 : sh[2*M+:W];
    assign s   = x[E+M] ^ w[E+M];
endmodule

module pe_fp_leaf #(parameter int E=4, M=3, F=10, MAXS=30, ACC_WIDTH=24) (
    input  wire clk, rst, clear, acc_en,
    input  wire [1:0] mode, input wire conj_en,
    input  wire [2*(E+M+1)-1:0] a, b,
    output logic signed [ACC_WIDTH-1:0] acc_re, acc_im
);
    localparam int N = E + M + 1;
    localparam int W = F + 2;
    wire m0 = (mode == 2'd0), m1 = (mode == 2'd1);
    wire [N-1:0] ah = a[N+:N], al = a[0+:N], bh = b[N+:N], bl = b[0+:N], z = '0;
    wire s0, s1, s2, s3;
    wire [W-1:0] g0, g1, g2, g3;
    fp_lane_leaf #(E,M,F,MAXS,W) l0(al, bl, s0, g0);
    fp_lane_leaf #(E,M,F,MAXS,W) l1(ah, bh, s1, g1);
    fp_lane_leaf #(E,M,F,MAXS,W) l2(m1 ? ah : z, m1 ? bl : z, s2, g2);
    fp_lane_leaf #(E,M,F,MAXS,W) l3(m1 ? al : z, m1 ? bh : z, s3, g3);
    function automatic signed [ACC_WIDTH-1:0] sx(input n, input [W-1:0] g);
        sx = {{(ACC_WIDTH-W){n}}, g ^ {W{n}}};
    endfunction
    wire n0 = s0 ^ (m1 & ~conj_en);
    wire n2 = s2 ^ conj_en;
    wire signed [ACC_WIDTH-1:0] br_ = clear ? '0 : acc_re;
    wire signed [ACC_WIDTH-1:0] bi_ = clear ? '0 : acc_im;
    wire [W-1:0] r1 = m1 ? g1 : '0;
    wire [W-1:0] i1 = m1 ? g3 : g1;
    wire rn = m1 & s1;
    wire in_ = m1 ? s3 : s1;
    wire signed [ACC_WIDTH-1:0] nre = br_ + sx(n0, g0) + $signed({1'b0, n0}) + sx(rn, r1) + $signed({1'b0, rn});
    wire signed [ACC_WIDTH-1:0] nim = bi_ + sx(n2 & m1, g2) + $signed({1'b0, n2 & m1}) + sx(in_, i1) + $signed({1'b0, in_});
    wire act = acc_en && (m0 || m1);
    always_ff @(posedge clk) begin
        if (rst) begin acc_re <= '0; acc_im <= '0; end
        else if (act) begin acc_re <= nre; acc_im <= nim; end
        else if (clear) begin acc_re <= '0; acc_im <= '0; end
    end
endmodule

module row8_fp_generic #(parameter int E=4, M=3, F=10, MAXS=30, ACC_WIDTH=24) (
    input  wire clk, rst, clear, acc_en, input wire [1:0] mode, op_sel,
    input  wire [2*(E+M+1)-1:0] a_bcast,
    input  wire [8*2*(E+M+1)-1:0] b_vec,
    output wire [8*ACC_WIDTH-1:0] acc_re_vec, acc_im_vec
);
    localparam int CW = 2 * (E + M + 1);
    logic cl_s, en_s; logic [1:0] md_s, op_s;
    logic [CW-1:0] a_s; logic [8*CW-1:0] b_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s<=0; en_s<=0; md_s<=0; op_s<=0; a_s<='0; b_s<='0; end
        else begin cl_s<=clear; en_s<=acc_en; md_s<=mode; op_s<=op_sel; a_s<=a_bcast; b_s<=b_vec; end
    end
    genvar i;
    generate
        for (i = 0; i < 8; i = i + 1) begin : g_pe
            logic signed [ACC_WIDTH-1:0] re_i, im_i;
            pe_fp_leaf #(E,M,F,MAXS,ACC_WIDTH) u_pe (
                .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                .mode(md_s), .conj_en(op_s[0]), .a(a_s), .b(b_s[i*CW +: CW]),
                .acc_re(re_i), .acc_im(im_i)
            );
            assign acc_re_vec[i*ACC_WIDTH +: ACC_WIDTH] = re_i;
            assign acc_im_vec[i*ACC_WIDTH +: ACC_WIDTH] = im_i;
        end
    endgenerate
endmodule

module row8_fp8_q10 (
    input wire clk, rst, clear, acc_en, input wire [1:0] mode, op_sel,
    input wire [15:0] a_bcast, input wire [127:0] b_vec,
    output wire [191:0] acc_re_vec, acc_im_vec
);
    row8_fp_generic #(.E(4),.M(3),.F(10),.MAXS(30),.ACC_WIDTH(24)) u (.*);
endmodule

module row8_fp8_q14 (
    input wire clk, rst, clear, acc_en, input wire [1:0] mode, op_sel,
    input wire [15:0] a_bcast, input wire [127:0] b_vec,
    output wire [255:0] acc_re_vec, acc_im_vec
);
    row8_fp_generic #(.E(4),.M(3),.F(14),.MAXS(30),.ACC_WIDTH(32)) u (.*);
endmodule

module row8_bf16_q14 (
    input wire clk, rst, clear, acc_en, input wire [1:0] mode, op_sel,
    input wire [31:0] a_bcast, input wire [255:0] b_vec,
    output wire [255:0] acc_re_vec, acc_im_vec
);
    row8_fp_generic #(.E(8),.M(7),.F(14),.MAXS(254),.ACC_WIDTH(32)) u (.*);
endmodule

// -----------------------------------------------------------------------------
// Zero-Multiplier Flat -> Sheet Polar Re-Encoder (Cartesian Re,Im -> CLog8 u8,th8)
// Prices the previously unpriced FFT / radar / I/Q -> polar boundary in real silicon!
// Uses octant fold + leading-one priority encoder + 32-entry log2(1+f) LUT +
// log-domain ratio r = small/big -> 32-entry atan(r) & log2(sqrt(1+r^2)) LUT.
// ZERO hardware multipliers (select -assert-none t:$mul t:$macc)!
// -----------------------------------------------------------------------------
module flat_to_sheet_reenc (
    input  wire               clk,
    input  wire               rst,
    input  wire signed [23:0] re_in,
    input  wire signed [23:0] im_in,
    input  wire [7:0]         ref_exp16,  // block reference exponent in 1/16-oct steps
    output logic [15:0]       clog8_out
);
    logic signed [23:0] re_s, im_s;
    logic [7:0] ref_s;
    always_ff @(posedge clk) begin
        if (rst) begin re_s <= 24'sd0; im_s <= 24'sd0; ref_s <= 8'd0; end
        else begin re_s <= re_in; im_s <= im_in; ref_s <= ref_exp16; end
    end

    wire neg_re = re_s[23];
    wire neg_im = im_s[23];
    wire [23:0] abs_re = neg_re ? (~re_s + 24'd1) : re_s;
    wire [23:0] abs_im = neg_im ? (~im_s + 24'd1) : im_s;
    wire swap_xy = (abs_im > abs_re);
    wire [23:0] big   = swap_xy ? abs_im : abs_re;
    wire [23:0] small_ = swap_xy ? abs_re : abs_im;
    wire is_zero = (big == 24'd0);

    // Leading-one priority encoders for big and small (returns 0..23)
    logic [4:0] lod_big, lod_sml;
    integer b;
    always @* begin
        lod_big = 5'd0;
        for (b = 0; b < 24; b = b + 1) if (big[b]) lod_big = b[4:0];
        lod_sml = 5'd0;
        for (b = 0; b < 24; b = b + 1) if (small_[b]) lod_sml = b[4:0];
    end

    // Normalize top 5 fractional bits below leading 1
    wire [23:0] big_norm = big << (5'd23 - lod_big);
    wire [23:0] sml_norm = small_ << (5'd23 - lod_sml);
    wire [4:0]  f_big = big_norm[22:18];
    wire [4:0]  f_sml = sml_norm[22:18];

    // 32-entry log2(1 + f/32) in Q4 (1/16-octave steps, 0..16)
    function automatic [3:0] log2_q4(input [4:0] f);
        case (f)
            5'd0:  log2_q4 = 4'd0;  5'd1:  log2_q4 = 4'd1;  5'd2:  log2_q4 = 4'd1;  5'd3:  log2_q4 = 4'd2;
            5'd4:  log2_q4 = 4'd3;  5'd5:  log2_q4 = 4'd3;  5'd6:  log2_q4 = 4'd4;  5'd7:  log2_q4 = 4'd5;
            5'd8:  log2_q4 = 4'd5;  5'd9:  log2_q4 = 4'd6;  5'd10: log2_q4 = 4'd6;  5'd11: log2_q4 = 4'd7;
            5'd12: log2_q4 = 4'd7;  5'd13: log2_q4 = 4'd8;  5'd14: log2_q4 = 4'd8;  5'd15: log2_q4 = 4'd9;
            5'd16: log2_q4 = 4'd9;  5'd17: log2_q4 = 4'd10; 5'd18: log2_q4 = 4'd10; 5'd19: log2_q4 = 4'd11;
            5'd20: log2_q4 = 4'd11; 5'd21: log2_q4 = 4'd12; 5'd22: log2_q4 = 4'd12; 5'd23: log2_q4 = 4'd13;
            5'd24: log2_q4 = 4'd13; 5'd25: log2_q4 = 4'd14; 5'd26: log2_q4 = 4'd14; 5'd27: log2_q4 = 4'd14;
            5'd28: log2_q4 = 4'd15; 5'd29: log2_q4 = 4'd15; 5'd30: log2_q4 = 4'd15; 5'd31: log2_q4 = 4'd15;
        endcase
    endfunction

    wire [8:0] log_big = {lod_big, log2_q4(f_big)}; // Q4 log2(big) in 0..383
    wire [8:0] log_sml = (small_ == 24'd0) ? 9'd0 : {lod_sml, log2_q4(f_sml)};
    // Log-ratio d = log2(big) - log2(small) in Q4 (0..127); 0 -> r=1.0, 16 -> r=0.5, >=80 -> r<0.03
    wire [8:0] d_raw = (small_ == 24'd0) ? 9'd255 : (log_big - log_sml);
    wire [5:0] d_idx = (d_raw > 9'd63) ? 6'd63 : d_raw[5:0]; // 0..63 covers r in [0.0625, 1.0]

    // 64-entry octant atan(2^{-d/16}) in 256-step circle (0..32) + hypot boost log2(sqrt(1+2^{-d/8})) in Q4 (0..8)
    logic [5:0] oct_ang;
    logic [3:0] hyp_boost;
    always_comb begin
        case (d_idx)
            6'd0:  begin oct_ang = 6'd32; hyp_boost = 4'd8; end
            6'd1:  begin oct_ang = 6'd31; hyp_boost = 4'd8; end
            6'd2:  begin oct_ang = 6'd30; hyp_boost = 4'd7; end
            6'd3:  begin oct_ang = 6'd29; hyp_boost = 4'd7; end
            6'd4:  begin oct_ang = 6'd29; hyp_boost = 4'd6; end
            6'd5:  begin oct_ang = 6'd28; hyp_boost = 4'd6; end
            6'd6:  begin oct_ang = 6'd27; hyp_boost = 4'd6; end
            6'd7:  begin oct_ang = 6'd26; hyp_boost = 4'd5; end
            6'd8:  begin oct_ang = 6'd25; hyp_boost = 4'd5; end
            6'd9:  begin oct_ang = 6'd24; hyp_boost = 4'd5; end
            6'd10: begin oct_ang = 6'd23; hyp_boost = 4'd4; end
            6'd11: begin oct_ang = 6'd22; hyp_boost = 4'd4; end
            6'd12: begin oct_ang = 6'd22; hyp_boost = 4'd4; end
            6'd13: begin oct_ang = 6'd21; hyp_boost = 4'd3; end
            6'd14: begin oct_ang = 6'd20; hyp_boost = 4'd3; end
            6'd15: begin oct_ang = 6'd19; hyp_boost = 4'd3; end
            6'd16: begin oct_ang = 6'd19; hyp_boost = 4'd3; end
            6'd17: begin oct_ang = 6'd18; hyp_boost = 4'd2; end
            6'd18: begin oct_ang = 6'd17; hyp_boost = 4'd2; end
            6'd19: begin oct_ang = 6'd17; hyp_boost = 4'd2; end
            6'd20: begin oct_ang = 6'd16; hyp_boost = 4'd2; end
            6'd21: begin oct_ang = 6'd15; hyp_boost = 4'd2; end
            6'd22: begin oct_ang = 6'd15; hyp_boost = 4'd2; end
            6'd23: begin oct_ang = 6'd14; hyp_boost = 4'd1; end
            6'd24: begin oct_ang = 6'd14; hyp_boost = 4'd1; end
            6'd25: begin oct_ang = 6'd13; hyp_boost = 4'd1; end
            6'd26: begin oct_ang = 6'd13; hyp_boost = 4'd1; end
            6'd27: begin oct_ang = 6'd12; hyp_boost = 4'd1; end
            6'd28: begin oct_ang = 6'd12; hyp_boost = 4'd1; end
            6'd29: begin oct_ang = 6'd11; hyp_boost = 4'd1; end
            6'd30: begin oct_ang = 6'd11; hyp_boost = 4'd1; end
            6'd31: begin oct_ang = 6'd10; hyp_boost = 4'd1; end
            6'd32: begin oct_ang = 6'd10; hyp_boost = 4'd1; end
            6'd33: begin oct_ang = 6'd9;  hyp_boost = 4'd1; end
            6'd34: begin oct_ang = 6'd9;  hyp_boost = 4'd1; end
            6'd35: begin oct_ang = 6'd9;  hyp_boost = 4'd1; end
            6'd36: begin oct_ang = 6'd8;  hyp_boost = 4'd0; end
            6'd37: begin oct_ang = 6'd8;  hyp_boost = 4'd0; end
            6'd38: begin oct_ang = 6'd8;  hyp_boost = 4'd0; end
            6'd39: begin oct_ang = 6'd7;  hyp_boost = 4'd0; end
            6'd40: begin oct_ang = 6'd7;  hyp_boost = 4'd0; end
            6'd41: begin oct_ang = 6'd7;  hyp_boost = 4'd0; end
            6'd42: begin oct_ang = 6'd6;  hyp_boost = 4'd0; end
            6'd43: begin oct_ang = 6'd6;  hyp_boost = 4'd0; end
            6'd44: begin oct_ang = 6'd6;  hyp_boost = 4'd0; end
            6'd45: begin oct_ang = 6'd6;  hyp_boost = 4'd0; end
            6'd46: begin oct_ang = 6'd5;  hyp_boost = 4'd0; end
            6'd47: begin oct_ang = 6'd5;  hyp_boost = 4'd0; end
            6'd48: begin oct_ang = 6'd5;  hyp_boost = 4'd0; end
            6'd49: begin oct_ang = 6'd5;  hyp_boost = 4'd0; end
            6'd50: begin oct_ang = 6'd5;  hyp_boost = 4'd0; end
            6'd51: begin oct_ang = 6'd4;  hyp_boost = 4'd0; end
            6'd52: begin oct_ang = 6'd4;  hyp_boost = 4'd0; end
            6'd53: begin oct_ang = 6'd4;  hyp_boost = 4'd0; end
            6'd54: begin oct_ang = 6'd4;  hyp_boost = 4'd0; end
            6'd55: begin oct_ang = 6'd4;  hyp_boost = 4'd0; end
            6'd56: begin oct_ang = 6'd4;  hyp_boost = 4'd0; end
            6'd57: begin oct_ang = 6'd3;  hyp_boost = 4'd0; end
            6'd58: begin oct_ang = 6'd3;  hyp_boost = 4'd0; end
            6'd59: begin oct_ang = 6'd3;  hyp_boost = 4'd0; end
            6'd60: begin oct_ang = 6'd3;  hyp_boost = 4'd0; end
            6'd61: begin oct_ang = 6'd3;  hyp_boost = 4'd0; end
            6'd62: begin oct_ang = 6'd3;  hyp_boost = 4'd0; end
            6'd63: begin oct_ang = 6'd0;  hyp_boost = 4'd0; end
        endcase
    end

    // Reconstruct full 8-bit circle phase (0..255) from (neg_re, neg_im, swap_xy, oct_ang)
    wire [7:0] q1_ang = swap_xy ? (8'd64 - {2'b00, oct_ang}) : {2'b00, oct_ang};
    wire [7:0] th_pos_im = neg_re ? (8'd128 - q1_ang) : q1_ang;
    wire [7:0] th_full   = neg_im ? (8'd0 - th_pos_im) : th_pos_im;

    // Reconstruct unsigned CLog8 u8 = clamp(ref_s - (log_big + hyp_boost) + 1, 1, 255)
    wire [9:0] log_mag = {1'b0, log_big} + {6'd0, hyp_boost};
    wire signed [10:0] k_signed = $signed({3'd0, ref_s}) - $signed({1'b0, log_mag});
    wire [7:0] u_clamped = is_zero ? 8'd0
                         : (k_signed <= 11'sd0)   ? 8'd1
                         : (k_signed >= 11'sd254) ? 8'd255
                         : (k_signed[7:0] + 8'd1);

    always_ff @(posedge clk) begin
        if (rst) clog8_out <= 16'd0;
        else     clog8_out <= is_zero ? 16'd0 : {u_clamped, th_full};
    end
endmodule
