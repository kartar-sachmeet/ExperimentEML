module mac_bank (
    input wire clk,rst,valid,first,last,
    input wire [33:0] activation,
    input wire [13:0] weight [0:31],
    input wire [6:0] fraction [0:31],
    output wire accept,done,fault,
    output wire [63:0] result [0:31]
);
    localparam [63:0] MAXV = 64'h7fff_ffff_ffff_ffff;
    localparam [63:0] MINV = 64'h8000_0000_0000_0001;

    // Return {overflow, magnitude}. The guard bit alone implements half-up.
    function automatic [63:0] mshift(input [62:0] mag, input signed [8:0] k);
        reg [125:0] left;
        reg [63:0] right;
        reg overflow;
        begin
            left = {63'd0,mag} << k[5:0];
            right = {mag,1'b0} >> (-k);
            overflow = (k >= 63) ? (|mag) : (|left[125:63]);
            if (k < 0)
                mshift = {1'b0,right[63:1]} + {63'd0,right[0]};
            else
                mshift = overflow ? {64{1'b1}} : {1'b0,left[62:0]};
        end
    endfunction

    // Input, multiply, product register, alignment, sign, accumulation,
    // absolute value, Q32.32 alignment, output.
    reg [8:0] v, ending;
    reg [4:0] starting;
    always @(posedge clk) begin
        v <= rst ? 9'd0 : {v[7:0],valid};
        ending <= {ending[7:0],last};
        starting <= {starting[3:0],first};
    end
    assign accept = valid;
    assign done = v[8] && ending[8];
    wire [31:0] errors;
    assign fault = |errors;

    for (genvar i=0; i<32; i=i+1) begin : lanes
        reg [6:0] saved_f, f0,f1,f2,f3,f4,f5,f6;
        wire [6:0] f = first ? fraction[i] : saved_f;
        wire [5:0] ew = weight[i][12:7];
        reg [25:0] ma;
        reg [7:0] mw;
        (* use_dsp = "yes" *) reg [33:0] mult;
        reg [33:0] product;
        reg signed [8:0] k0,k1,k2;
        reg [3:0] neg;
        reg [63:0] aligned, term;
        always @(posedge clk) begin
            if (rst) saved_f <= 7'd32;
            else if (valid && first) saved_f <= fraction[i];
            {f6,f5,f4,f3,f2,f1,f0} <= {f5,f4,f3,f2,f1,f0,f};
            neg <= {neg[2:0],activation[32] ^ weight[i][13]};
            ma <= activation[25:0];
            mw <= (activation[33] || ew==0) ? 8'd0 : {1'b1,weight[i][6:0]};
            k0 <= {3'd0,activation[31:26]} + {3'd0,ew} + {2'd0,f} - 9'd98;
            k1 <= k0;
            k2 <= k1;
            mult <= ma * mw;
            product <= mult;
            aligned <= mshift({29'd0,product},k2);
            term <= neg[3] ? 64'd0 - {1'b0,aligned[62:0]} : {1'b0,aligned[62:0]};
        end

        reg [63:0] acc;
        wire [63:0] base = starting[4] ? 64'd0 : acc;
        wire [64:0] sum = {base[63],base} + {term[63],term};
        wire hi = !sum[64] && sum[63];
        wire lo = sum[64] && sum[63:0] < MINV;
        reg [62:0] magnitude;
        reg sign6,sign7;
        reg [63:0] scaled, out_q;
        reg bad;
        always @(posedge clk) begin
            if (rst) begin
                acc <= 0;
                bad <= 0;
            end else begin
                if (v[4]) acc <= hi ? MAXV : lo ? MINV : sum[63:0];
                if ((v[3] && (aligned[63] || f3 > 100)) ||
                    (v[4] && (hi || lo)) ||
                    (v[7] && ending[7] && scaled[63])) bad <= 1;
            end
            magnitude <= acc[63] ? 63'd0 - acc[62:0] : acc[62:0];
            sign6 <= acc[63];
            sign7 <= sign6;
            scaled <= mshift(magnitude,9'sd32 - $signed({2'd0,f6}));
            if (v[7] && ending[7])
                out_q <= sign7 ? 64'd0 - {1'b0,scaled[62:0]} : {1'b0,scaled[62:0]};
        end
        assign errors[i] = bad;
        assign result[i] = out_q;
    end
endmodule
