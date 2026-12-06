`timescale 1ns/1ps
// ============================================================================
// Project #3: Radix-4 Booth Arithmetic Unit (sequential)  --  SKELETON
//   Module name and ports are fixed: the TA testbench connects to them.
//   Rules: no "*" anywhere in rtl/; no "+" / "-" in the datapath
//          (use your own adder modules). "+" is allowed for the FSM counter.
// ============================================================================
module booth_mac_seq (
    input                    clk,
    input                    rst_n,      // active-low asynchronous reset
    input                    in_valid,   // sampled only when state == IDLE
    input             [1:0]  op,         // 00 MUL, 01 MAC, 10 MSUB, 11 CLR
    input  signed     [15:0] A,
    input  signed     [15:0] B,
    output reg               out_valid,  // 1 for one cycle when Result is updated
    output reg signed [39:0] Result      // R[n]
);

    // ------------------------------------------------------------------
    // FSM: IDLE -> CALC (8 cycles) -> DONE -> IDLE
    // ------------------------------------------------------------------
    localparam [1:0] IDLE = 2'd0,
                     CALC = 2'd1,
                     DONE = 2'd2;

    reg [1:0] state;
    reg [2:0] cnt;                // counts the 8 CALC cycles

    // ------------------------------------------------------------------
    // Input registers: load op, A, B only at a clock edge where
    // state == IDLE and in_valid == 1 (inputs during CALC / DONE are ignored)
    // ------------------------------------------------------------------
    reg        [1:0]  op_r;
    reg signed [15:0] a_r;
    reg signed [15:0] b_r;

    // ------------------------------------------------------------------
    // Datapath registers
    // TODO: declare the register(s) that hold the partial product during
    //       CALC. Choose the width yourself.
    // ------------------------------------------------------------------

    // ------------------------------------------------------------------
    // Datapath (combinational): use your own modules from rtl/
    // TODO: Booth encoder : the 3-bit group of B for this cycle
    // TODO: PP generator  : 0, +A, -A, +2A or -2A
    // TODO: adder         : partial product + PP          (Step 0: ripple-carry)
    // TODO: accumulate    : Result update by op_r with saturation
    //                                                     (Step 0: ripple-carry,
    //                                                      compare after the add)
    // ------------------------------------------------------------------

    // ------------------------------------------------------------------
    // Sequential logic
    // ------------------------------------------------------------------
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state     <= IDLE;
            cnt       <= 3'd0;
            op_r      <= 2'b00;
            a_r       <= 16'sd0;
            b_r       <= 16'sd0;
            out_valid <= 1'b0;
            Result    <= 40'sd0;
        end else begin
            out_valid <= 1'b0;
            case (state)
                IDLE: begin
                    // TODO: if in_valid = 1, latch op, A, B, clear the
                    //       partial product and go to CALC
                end
                CALC: begin
                    // TODO: handle one radix-4 group of B in this cycle;
                    //       after the 8th cycle go to DONE
                end
                DONE: begin
                    // TODO: update Result by op_r (MUL / MAC / MSUB / CLR),
                    //       set out_valid = 1 and go back to IDLE
                end
                default: state <= IDLE;
            endcase
        end
    end

endmodule
