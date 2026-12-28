module CLKGATE_X1(input CK,E,output GCK); reg h; always @* if(!CK) h=E; assign GCK=CK&h; endmodule
