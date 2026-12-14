

  attribute \src "/share/xilinx/urams_map.v:128.4-151.3"
  attribute \module_not_derived 1
  cell $pub@5077 $pub@1079  # \URAM288  # \mem.0.0
    parameter $pub@5144 "PARITY_INTERLEAVED"
    parameter $pub@5145 "PARITY_INTERLEAVED"
    parameter $pub@5146 "FALSE"
    parameter $pub@5151 "FALSE"
    parameter $pub@5152 "FALSE"
    parameter $pub@4435 1'0
    parameter $pub@5163 "FALSE"
    parameter $pub@5164 "FALSE"
    parameter $pub@5169 "ASYNC"
    parameter $pub@5170 "ASYNC"
    connect $pub@5104 { 11'00000000000 $pub@1059 }  # \ADDR_A { 11'00000000000 \ra }
    connect $pub@5106 9'000000000  # \BWE_A 9'000000000
    connect $pub@5128 $pub@1058  # \EN_A \re
    connect $pub@5138 1'0  # \RDB_WR_A 1'0
    connect $pub@5130 1'0  # \INJECT_DBITERR_A 1'0
    connect $pub@5132 1'0  # \INJECT_SBITERR_A 1'0
    connect $pub@5140 1'0  # \RST_A 1'0
    connect $pub@5126 72'x  # \DIN_A 72'x
    connect $pub@5098 { $priv@110595 [14] $pub@1063 [62] $pub@1063 [53] $pub@1063 [44] $pub@1063 [35] $pub@1063 [26] $pub@1063 [17] $pub@1063 [8] $priv@110595 [6:0] $pub@1063 [63] $pub@1063 [61:54] $pub@1063 [52:45] $pub@1063 [43:36] $pub@1063 [34:27] $pub@1063 [25:18] $pub@1063 [16:9] $pub@1063 [7:0] }  # \DOUT_A { $abc$86114$auto$rtlil_bufnorm.cc:318:bufNormalize$50652 [14] \q [62] \q [53] \q [44] \q [35] \q [26] \q [17] \q [8] $abc$86114$auto$rtlil_bufnorm.cc:318:bufNormalize$50652 [6:0] \q [63] \q [61:54] \q [52:45] \q [43:36] \q [34:27] \q [25:18] \q [16:9] \q [7:0] }
    connect $pub@5105 { 11'00000000000 $pub@1056 }  # \ADDR_B { 11'00000000000 \wa }
    connect $pub@5107 { 1'0 $pub@1055 $pub@1055 $pub@1055 $pub@1055 $pub@1055 $pub@1055 $pub@1055 $pub@1055 }  # \BWE_B { 1'0 \we \we \we \we \we \we \we \we }
    connect $pub@5129 1'1  # \EN_B 1'1
    connect $pub@5139 $pub@1055  # \RDB_WR_B \we
    connect $pub@5131 1'0  # \INJECT_DBITERR_B 1'0
    connect $pub@5133 1'0  # \INJECT_SBITERR_B 1'0
    connect $pub@5141 1'0  # \RST_B 1'0
    connect $pub@5127 { 1'x $pub@1057 [62] $pub@1057 [53] $pub@1057 [44] $pub@1057 [35] $pub@1057 [26] $pub@1057 [17] $pub@1057 [8] 7'x $pub@1057 [63] $pub@1057 [61:54] $pub@1057 [52:45] $pub@1057 [43:36] $pub@1057 [34:27] $pub@1057 [25:18] $pub@1057 [16:9] $pub@1057 [7:0] }  # \DIN_B { 1'x \wd [62] \wd [53] \wd [44] \wd [35] \wd [26] \wd [17] \wd [8] 7'x \wd [63] \wd [61:54] \wd [52:45] \wd [43:36] \wd [34:27] \wd [25:18] \wd [16:9] \wd [7:0] }
    connect $pub@5099 $priv@110869  # \DOUT_B $abc$86114$auto$rtlil_bufnorm.cc:318:bufNormalize$50651
    connect \CLK \clk
    connect $pub@5022 1'0  # \SLEEP 1'0
  end
