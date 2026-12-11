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
    // Step 0, lecture p.173. Both zero patterns suppress neg.
    assign one = bits[1] ^ bits[0];
    assign two = (~bits[2] & bits[1] & bits[0]) |
                 ( bits[2] & ~bits[1] & ~bits[0]);
    assign neg = bits[2] & ~(bits[1] & bits[0]);
endmodule
