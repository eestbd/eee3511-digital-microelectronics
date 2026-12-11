`timescale 1ns/1ps
// ============================================================================
// Step 2: 4-bit block CLA with a group-level Brent-Kung prefix tree.
// Preserve the Step 0 interface: s is the low W bits, cout is the final carry.
// For subtraction, the caller supplies a complemented b and cin=1.
// Each block computes its bit carries and group generate by lookahead.
// A truncated sparse Brent-Kung tree computes carries between real blocks.
// Arithmetic in ceil_log2, localparams and generate indices is elaboration-time only.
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
    // Ceiling log2 of the number of real blocks, evaluated at elaboration.
    function integer ceil_log2;
        input integer n;
        integer remainder;
        begin
            remainder = n - 1;
            ceil_log2 = 0;
            while (remainder > 0) begin
                remainder = remainder >> 1;
                ceil_log2 = ceil_log2 + 1;
            end
        end
    endfunction

    localparam BLOCKS = (W + 3) / 4;
    localparam UP_LEVELS = ceil_log2(BLOCKS);
    localparam DOWN_LEVELS = (UP_LEVELS > 0) ? UP_LEVELS - 1 : 0;
    wire [BLOCKS:0] block_carry;

    // Flatten stage-major arrays for Verilog-2005. Stage zero contains
    // the real group P/G of each block, including a short final block.
    wire [(UP_LEVELS+1)*BLOCKS-1:0] up_p, up_g;
    wire [(DOWN_LEVELS+1)*BLOCKS-1:0] down_p, down_g;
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
            assign up_p[k] = group_p;
            assign up_g[k] = group_g;
        end
    endgenerate

    // Brent-Kung reduction (up sweep): combine right endpoints of
    // aligned pairs of 2^u groups. Skip nodes outside the actual width.
    genvar u, ui;
    generate
        for (u = 0; u < UP_LEVELS; u = u + 1) begin : g_up
            localparam DIST = 1 << u;
            for (ui = 0; ui < BLOCKS; ui = ui + 1) begin : g_node
                if ((ui >= DIST) && ((ui+1) % (2*DIST) == 0)) begin : g_merge
                    assign up_g[(u+1)*BLOCKS+ui] =
                        up_g[u*BLOCKS+ui] |
                        (up_p[u*BLOCKS+ui] & up_g[u*BLOCKS+ui-DIST]);
                    assign up_p[(u+1)*BLOCKS+ui] =
                        up_p[u*BLOCKS+ui] & up_p[u*BLOCKS+ui-DIST];
                end else begin : g_copy
                    assign up_g[(u+1)*BLOCKS+ui] = up_g[u*BLOCKS+ui];
                    assign up_p[(u+1)*BLOCKS+ui] = up_p[u*BLOCKS+ui];
                end
            end
        end
    endgenerate

    assign down_p[0 +: BLOCKS] = up_p[UP_LEVELS*BLOCKS +: BLOCKS];
    assign down_g[0 +: BLOCKS] = up_g[UP_LEVELS*BLOCKS +: BLOCKS];

    // Brent-Kung distribution (down sweep): fill prefixes of the
    // intermediate right endpoints. Each participating left index
    // is strictly within the generated vector and already a prefix.
    genvar d, di;
    generate
        for (d = 0; d < DOWN_LEVELS; d = d + 1) begin : g_down
            localparam DIST = 1 << (DOWN_LEVELS-d-1);
            for (di = 0; di < BLOCKS; di = di + 1) begin : g_node
                if ((di >= 3*DIST-1) && ((di+1) % (2*DIST) == DIST)) begin : g_merge
                    assign down_g[(d+1)*BLOCKS+di] =
                        down_g[d*BLOCKS+di] |
                        (down_p[d*BLOCKS+di] & down_g[d*BLOCKS+di-DIST]);
                    assign down_p[(d+1)*BLOCKS+di] =
                        down_p[d*BLOCKS+di] & down_p[d*BLOCKS+di-DIST];
                end else begin : g_copy
                    assign down_g[(d+1)*BLOCKS+di] = down_g[d*BLOCKS+di];
                    assign down_p[(d+1)*BLOCKS+di] = down_p[d*BLOCKS+di];
                end
            end
        end
    endgenerate

    // Every final tree node is the inclusive prefix of blocks [i:0].
    // Apply cin once to that prefix to obtain the next block's carry.
    genvar i;
    generate
        for (i = 0; i < BLOCKS; i = i + 1) begin : g_prefix_carry
            assign block_carry[i+1] =
                down_g[DOWN_LEVELS*BLOCKS+i] |
                (down_p[DOWN_LEVELS*BLOCKS+i] & cin);
        end
    endgenerate

    assign cout = block_carry[BLOCKS];
endmodule
