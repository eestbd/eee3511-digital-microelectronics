`timescale 1ns/1ps
// ============================================================================
// Step 1: grouped carry-lookahead adder (4-bit groups).
// Preserve the Step 0 interface: s is the low W bits, cout is the final carry.
// For subtraction, the caller supplies a complemented b and cin=1.
// Each block computes its bit carries and group generate by lookahead.  Only
// group-level carries ripple from one block to the next (no prefix tree).
// All arithmetic in localparams/generate indices is elaboration-time only.
// W must be positive; the last block contains exactly the remaining bits.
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
    localparam BLOCKS = (W + 3) / 4;
    wire [BLOCKS:0] block_carry;
    assign block_carry[0] = cin;

    genvar k;
    generate
        for (k = 0; k < BLOCKS; k = k + 1) begin : g_block
            localparam LOW = 4 * k;
            localparam BW = ((W - LOW) >= 4) ? 4 : (W - LOW);

            wire [BW-1:0] p;
            wire [BW-1:0] g;
            wire [BW-1:0] c;
            wire group_p, group_g;

            assign p = a[LOW +: BW] ^ b[LOW +: BW];
            assign g = a[LOW +: BW] & b[LOW +: BW];
            assign group_p = &p;

            // Generate the carry out of the block with cin excluded.
            // Elaborate only the branch that matches the actual group width.
            if (BW == 4) begin : g_width4
                assign group_g = g[3] |
                                 (p[3] & g[2]) |
                                 (p[3] & p[2] & g[1]) |
                                 (p[3] & p[2] & p[1] & g[0]);
            end else if (BW == 3) begin : g_width3
                assign group_g = g[2] |
                                 (p[2] & g[1]) |
                                 (p[2] & p[1] & g[0]);
            end else if (BW == 2) begin : g_width2
                assign group_g = g[1] | (p[1] & g[0]);
            end else begin : g_width1
                assign group_g = g[0];
            end

            // The local carry into each sum bit is an expanded lookahead
            // expression of the block input carry, never the previous bit carry.
            assign c[0] = block_carry[k];
            if (BW >= 2) begin : g_carry1
                assign c[1] = g[0] | (p[0] & block_carry[k]);
            end
            if (BW >= 3) begin : g_carry2
                assign c[2] = g[1] |
                               (p[1] & g[0]) |
                               (p[1] & p[0] & block_carry[k]);
            end
            if (BW >= 4) begin : g_carry3
                assign c[3] = g[2] |
                               (p[2] & g[1]) |
                               (p[2] & p[1] & g[0]) |
                               (p[2] & p[1] & p[0] & block_carry[k]);
            end

            assign s[LOW +: BW] = p ^ c;
            assign block_carry[k+1] = group_g | (group_p & block_carry[k]);
        end
    endgenerate

    assign cout = block_carry[BLOCKS];
endmodule
