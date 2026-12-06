`timescale 1ns/1ps
// ============================================================================
// W-bit adder  --  SKELETON (example interface, you may change it)
//   s = a + b + cin  (for a - b, use b = ~b and cin = 1)
//   Step 0: ripple-carry from full adders.
//   Later steps: replace the inside with a tree adder (Brent-Kung, ...).
//   Do not use "+" here: build it from logic gates.
// ============================================================================
module adder #(
    parameter W = 40
) (
    input  [W-1:0] a,
    input  [W-1:0] b,
    input          cin,
    output [W-1:0] s,
    output         cout
);
    // TODO: write the adder
    assign s    = {W{1'b0}};
    assign cout = 1'b0;
endmodule
