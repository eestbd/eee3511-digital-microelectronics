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
    // Step 0: one carry passes through each full-adder bit in order.
    // Only the generate index arithmetic is evaluated at elaboration.
    wire [W:0] carry;
    assign carry[0] = cin;

    genvar i;
    generate
        for (i = 0; i < W; i = i + 1) begin : g_bit
            wire p;
            assign p          = a[i] ^ b[i];
            assign s[i]       = p ^ carry[i];
            assign carry[i+1] = (a[i] & b[i]) | (p & carry[i]);
        end
    endgenerate

    assign cout = carry[W];
endmodule
