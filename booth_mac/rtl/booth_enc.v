`timescale 1ns/1ps
// ============================================================================
// Radix-4 Booth encoder  --  SKELETON (example interface, you may change it)
//   bits = {Q[2k+1], Q[2k], Q[2k-1]}
//   one = 1 : select M,  two = 1 : select 2M,  neg = 1 : negative
// ============================================================================
module booth_enc (
    input  [2:0] bits,
    output       one,
    output       two,
    output       neg
);
    // TODO: write the encoder logic (see the lecture: PP generator circuit)
    assign one = 1'b0;
    assign two = 1'b0;
    assign neg = 1'b0;
endmodule
