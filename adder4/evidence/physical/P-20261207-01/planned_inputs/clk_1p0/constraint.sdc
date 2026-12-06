current_design adder4

set clk_period 1.0         ;# ns  <- change only this value

create_clock -name core_clock \
  -period $clk_period [get_ports clk]

set din  [get_ports {a[*] b[*]}]
set dout [all_outputs]

set_input_delay  -max 0.20 -clock core_clock $din
set_input_delay  -min 0.00 -clock core_clock $din
set_output_delay -max 0.20 -clock core_clock $dout
set_output_delay -min 0.00 -clock core_clock $dout

set_false_path -from [get_ports rst_n]
