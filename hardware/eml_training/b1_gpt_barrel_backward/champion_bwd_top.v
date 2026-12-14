// A write takes port A; its registered output holds. Port B reads independently.
module b1_ram #(parameter W=32,A=11,DEPTH=1536)(input clk,we,input [A-1:0] wa,ra,rb,
 input [W-1:0] wd,output reg [W-1:0] qa,qb);
`ifndef ECP5
(* ram_style="ultra", cascade_height=1 *)
`endif
reg [W-1:0] mem[0:DEPTH-1];
wire [A-1:0] addr=we?wa:ra;
always @(posedge clk) begin
 if(we) mem[addr]<=wd;else qa<=mem[addr];
 qb<=mem[rb];
end
endmodule

module b1_lane(input clk,reset,start,input [1:0] command,input [7:0] length,
 input [6:0] param_slot,input [9:0] step_index,input [4:0] lr_shift,wd_shift,
 input hwe,input [2:0] kind,input [6:0] slot,input [4:0] ctx,input [31:0] data,
 output [31:0] dout,output busy,output reg fault,output [31:0] grad);
localparam IDLE=0,FETCH=1,FWD=2,SAVE=3,LEFT=4,RIGHT=5,REDUCE=6,WAIT_OPT=7,COPY=8;
reg [3:0] state;
reg [1:0] cmd;
reg [6:0] pc,last_pc,ps;
reg [5:0] tick;
reg [20:0] program_mem[0:127];
reg [20:0] op;
wire [6:0] dst=op[20:14],l=op[13:7],r=op[6:0];
assign busy=state!=IDLE;
wire active=(state==FWD || state==SAVE || state==LEFT || state==RIGHT || state==REDUCE);
wire issue=active && tick<24;
reg [6:0] valid_p;
reg [4:0] c0,c1,c2,c3,c4,c5,c6;
wire valid0=valid_p[0];
wire valid6=valid_p[6];
always @(posedge clk) begin
 valid_p<={valid_p[5:0],issue};
 c0<=issue?tick[4:0]:5'd0; c1<=c0; c2<=c1; c3<=c2; c4<=c3; c5<=c4; c6<=c5;
 if(reset) valid_p<=7'd0;
 if(!busy && hwe && kind==2) program_mem[slot]<=data[20:0];
 op<=program_mem[pc];
end
function [10:0] address;
 input [6:0] s;input [4:0] c;
 reg [10:0] ext;
 begin ext={4'd0,s};address=(ext<<3)+(ext<<2)+c[4:1];end
endfunction
function [11:0] tape_addr;
 input [6:0] p;input [4:0] c;
 reg [11:0] ext;
 begin ext={5'd0,p};tape_addr=(ext<<4)+(ext<<3)+c;end
endfunction
wire [31:0] y,wn,mn,vn;
wire [67:0] trace,taped,unused_tape;
b1_ram #(.W(68),.A(12),.DEPTH(3072)) tape_mem(clk,state==FWD && valid6,
 tape_addr(pc,c6),tape_addr(pc,issue?tick[4:0]:0),12'd0,trace,taped,unused_tape);
wire [31:0] a_out[0:1],b_out[0:1],bar_out[0:1];
wire [6:0] bs=state==LEFT?l:state==RIGHT?r:state==REDUCE?ps:dst;
wire [4:0] safe_ctx=(ctx<5'd24)?ctx:5'd0;
wire [4:0] rdctx=busy?(issue?tick[4:0]:5'd0):safe_ctx;
wire [10:0] ar=address(busy?l:slot,rdctx),br=address(r,rdctx);
wire [10:0] gr=address(busy?bs:slot,rdctx);
wire copy=state==COPY;
wire [4:0] wc=copy?tick[4:0]:busy?c6:ctx;
wire host_ctx_ok=(ctx<5'd24);
wire aw=(state==FWD && valid6)||copy||(!busy && hwe && kind==0 && host_ctx_ok);
wire gw=((state==FWD||state==SAVE||state==LEFT||state==RIGHT)&&valid6)||copy||(!busy && hwe && kind==1 && host_ctx_ok);
wire [10:0] av=address(copy?ps:busy?dst:slot,wc);
wire [10:0] gv=address(copy?ps:busy?bs:slot,wc);
wire [31:0] adata=copy?wn:busy?y:data;
wire [31:0] gdata=!busy?data:(state==LEFT||state==RIGHT)?y:0;
genvar k;
generate for(k=0;k<2;k=k+1) begin:bank
 wire [31:0] unused_gr;
 b1_ram act(clk,aw && wc[0]==k,av,ar,br,adata,a_out[k],b_out[k]);
 b1_ram bar(clk,gw && wc[0]==k,gv,gr,11'd0,gdata,bar_out[k],unused_gr);
end endgenerate
reg host_par;
always @(posedge clk) host_par<=ctx[0];
wire [31:0] oldbar=bar_out[c0[0]];
reg [31:0] saved[0:23];
always @(posedge clk) if(state==SAVE && valid0) saved[c0]<=oldbar;
wire [31:0] x=state==FWD?a_out[c0[0]]:saved[c0];
wire [31:0] b=state==FWD?b_out[c0[0]]:oldbar;
champion_bwd_cell cell_u(clk,state==FWD?2'd0:state==LEFT?2'd1:2'd2,x,b,taped,y,trace);
wire go_opt,opt_done;
b1_reduce24 reduce(clk,reset || (start && !busy),state==REDUCE && valid0,oldbar,go_opt,grad);
wire [31:0] w,m,v;
wire [6:0] si=busy?ps:slot;
wire [31:0] unused_w,unused_m,unused_v;
b1_ram #(.A(7),.DEPTH(128)) weights(clk,opt_done||(!busy&&hwe&&kind==3),si,si,7'd0,opt_done?wn:data,w,unused_w);
b1_ram #(.A(7),.DEPTH(128)) moments(clk,opt_done||(!busy&&hwe&&kind==4),si,si,7'd0,opt_done?mn:data,m,unused_m);
b1_ram #(.A(7),.DEPTH(128)) variances(clk,opt_done||(!busy&&hwe&&kind==5),si,si,7'd0,opt_done?vn:data,v,unused_v);
reg [9:0] step_latched;
reg [4:0] lr,decay;
champion_adamw_unit adam(clk,reset,go_opt,w,m,v,grad,step_latched,lr,decay,opt_done,wn,mn,vn);
assign dout=kind==0?a_out[host_par]:kind==1?bar_out[host_par]:kind==3?w:kind==4?m:v;
always @(posedge clk) begin
 if(reset) begin state<=IDLE;tick<=0;fault<=0;end
 else case(state)
 IDLE: if(start) begin
  if(command!=2'd1) fault<=0;
  tick<=0;cmd<=command;ps<=param_slot;
  step_latched<=step_index;lr<=lr_shift;decay<=wd_shift;
  last_pc<=length-1'b1;pc<=command==1?length-1'b1:0;
  if(command==2 && step_index!=0) state<=REDUCE;
  else if(command<2 && length>0 && length<=128) state<=FETCH;
  else fault<=1;
 end
 FETCH: begin tick<=0;state<=cmd==0?FWD:SAVE;end
 FWD,SAVE,LEFT,RIGHT,REDUCE: begin
  if(state==FWD && valid0 && (b[31] || b[30:23]==0)) fault<=1;
  if(tick==30) begin
   tick<=0;
   case(state)
    FWD: if(pc==last_pc) state<=IDLE;else begin pc<=pc+1'b1;state<=FETCH;end
    SAVE:state<=LEFT;
    LEFT:state<=RIGHT;
    RIGHT:if(pc==0) state<=IDLE;else begin pc<=pc-1'b1;state<=FETCH;end
    REDUCE:state<=WAIT_OPT;
   endcase
  end else tick<=tick+1'b1;
 end
 WAIT_OPT:if(opt_done) begin tick<=0;state<=COPY;end
 COPY:if(tick==23) state<=IDLE;else tick<=tick+1'b1;
 default:state<=IDLE;
 endcase
end
endmodule

module champion_bwd_top #(parameter N_LANES=1)(input clk,reset,start,input [1:0] command,
 input [7:0] length,input [6:0] param_slot,input [9:0] step_index,input [4:0] lr_shift,wd_shift,
 input hwe,input [2:0] kind,input [6:0] slot,input [4:0] ctx,input [31:0] data,input [5:0] lane,
 output [31:0] dout,grad,output busy,fault);
wire [31:0] out_l[0:N_LANES-1],grad_l[0:N_LANES-1];
wire [N_LANES-1:0] busy_l,fault_l;
genvar l;
generate for(l=0;l<N_LANES;l=l+1) begin:simd
 b1_lane core(clk,reset,start,command,length,param_slot,step_index,lr_shift,wd_shift,
 hwe&&(lane==l || kind==2),kind,slot,ctx,data,out_l[l],busy_l[l],fault_l[l],grad_l[l]);
end endgenerate
assign dout=out_l[lane];assign grad=grad_l[lane];assign busy=|busy_l;assign fault=|fault_l;
endmodule
