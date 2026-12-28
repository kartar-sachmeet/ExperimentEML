import AigCore

/-! Strict-parser controls on a two-input AND. The first two files are valid; each of the others has one
defect and must be rejected. `ok s` is the parser's verdict on `s`. -/

namespace CertiFlat.ParserTests
open VerifiedMathHW

def ok (s : String) : Bool := (parseAag s).isSome

theorem good_eof : ok "aag 3 2 0 1 1\n2\n4\n7\n6 4 2\ni0 a\ni1 b\no0 y\n" = true := by decide +kernel
theorem good_comment : ok "aag 3 2 0 1 1\n2\n4\n7\n6 4 2\no0 y\ni1 b\ni0 a\nc\n12 34\nanything" = true := by decide +kernel

theorem magic_wrong : ok "xyz 3 2 0 1 1\n2\n4\n7\n6 4 2\ni0 a\ni1 b\no0 y\n" = false := by decide +kernel
theorem magic_aig : ok "aig 3 2 0 1 1\n2\n4\n7\n6 4 2\ni0 a\ni1 b\no0 y\n" = false := by decide +kernel
theorem header_two_spaces : ok "aag  3 2 0 1 1\n2\n4\n7\n6 4 2\ni0 a\ni1 b\no0 y\n" = false := by decide +kernel
theorem header_leading_zero : ok "aag 03 2 0 1 1\n2\n4\n7\n6 4 2\ni0 a\ni1 b\no0 y\n" = false := by decide +kernel
theorem header_wrong_max : ok "aag 4 2 0 1 1\n2\n4\n7\n6 4 2\ni0 a\ni1 b\no0 y\n" = false := by decide +kernel
theorem header_extra_field : ok "aag 3 2 0 1 1 0\n2\n4\n7\n6 4 2\ni0 a\ni1 b\no0 y\n" = false := by decide +kernel
theorem line_before_header : ok "2\naag 3 2 0 1 1\n4\n7\n6 4 2\ni0 a\ni1 b\no0 y\n" = false := by decide +kernel
theorem latch : ok "aag 3 1 1 1 1\n2\n4 2\n7\n6 4 2\ni0 a\no0 y\n" = false := by decide +kernel
theorem extra_gate_line : ok "aag 3 2 0 1 1\n2\n4\n7\n6 4 2\n8 4 2\ni0 a\ni1 b\no0 y\n" = false := by decide +kernel
theorem forward_reference : ok "aag 4 2 0 1 2\n2\n4\n7\n6 8 2\n8 4 2\ni0 a\ni1 b\no0 y\n" = false := by decide +kernel
theorem trailing_space : ok "aag 3 2 0 1 1\n2 \n4\n7\n6 4 2\ni0 a\ni1 b\no0 y\n" = false := by decide +kernel
theorem carriage_return : ok "aag 3 2 0 1 1\r\n2\n4\n7\n6 4 2\ni0 a\ni1 b\no0 y\n" = false := by decide +kernel
theorem symbol_missing : ok "aag 3 2 0 1 1\n2\n4\n7\n6 4 2\ni0 a\no0 y\n" = false := by decide +kernel
theorem symbol_duplicate : ok "aag 3 2 0 1 1\n2\n4\n7\n6 4 2\ni0 a\ni0 b\no0 y\n" = false := by decide +kernel
theorem symbol_extra : ok "aag 3 2 0 1 1\n2\n4\n7\n6 4 2\ni0 a\ni1 b\no0 y\no0 z\n" = false := by decide +kernel
theorem symbol_out_of_range : ok "aag 3 2 0 1 1\n2\n4\n7\n6 4 2\ni0 a\ni2 b\no0 y\n" = false := by decide +kernel
theorem symbol_empty_name : ok "aag 3 2 0 1 1\n2\n4\n7\n6 4 2\ni0 a\ni1 \no0 y\n" = false := by decide +kernel
theorem symbols_after_comment : ok "aag 3 2 0 1 1\n2\n4\n7\n6 4 2\ni0 a\ni1 b\nc\no0 y\n" = false := by decide +kernel
theorem garbage_after_symbols : ok "aag 3 2 0 1 1\n2\n4\n7\n6 4 2\ni0 a\ni1 b\no0 y\njunk\n" = false := by decide +kernel
theorem comment_marker_not_alone : ok "aag 3 2 0 1 1\n2\n4\n7\n6 4 2\ni0 a\ni1 b\no0 y\ncomment\n" = false := by decide +kernel
theorem no_final_newline : ok "aag 3 2 0 1 1\n2\n4\n7\n6 4 2\ni0 a\ni1 b\no0 y" = false := by decide +kernel

end CertiFlat.ParserTests

#print axioms VerifiedMathHW.parseAag_canonical
#print axioms CertiFlat.ParserTests.good_comment
#print axioms CertiFlat.ParserTests.symbol_duplicate
