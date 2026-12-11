`timescale 1ns/1ps
// ============================================================================
// Project #3: Radix-4 Booth Arithmetic Unit (sequential)  --  STEP 0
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
    // Datapath registers (lecture pp.172,176-177).
    // S and q hold the functional input representations captured at E0.
    // a_r and b_r above retain the original skeleton's capture mirrors.
    // ------------------------------------------------------------------
    reg signed [31:0] S;
    reg signed [31:0] R;
    reg        [15:0] q;
    reg               q_prev;

    // ------------------------------------------------------------------
    // CALC datapath: recode exactly one radix-4 group, select a shifted
    // multiple, then conditionally complement it with carry-in for negation.
    // Lecture pp.173-175; direct 32-bit Ripple Carry Adder.
    // ------------------------------------------------------------------
    wire one, two, neg;
    wire signed [31:0] X, Y, D;

    booth_enc u_enc (
        .bits({q[1:0], q_prev}),
        .one(one),
        .two(two),
        .neg(neg)
    );

    assign X = two ? (S << 1) : (one ? S : 32'sd0);
    assign Y = X ^ {32{neg}};

    adder #(.W(32)) u_calc (
        .a(R),
        .b(Y),
        .cin(neg),
        .s(D),
        .cout()
    );

    // ------------------------------------------------------------------
    // DONE datapath (lecture pp.178-179): 41-bit arithmetic captures a
    // sign-extension bit for saturation after the direct Ripple Carry Adder.
    // ------------------------------------------------------------------
    wire signed [40:0] product41;
    wire signed [40:0] result41;
    wire sub_final;
    wire [40:0] final_b, final_sum;

    assign product41 = {{9{R[31]}}, R};
    assign result41  = {Result[39], Result};
    assign sub_final = (op_r == 2'b10);
    assign final_b   = product41 ^ {41{sub_final}};

    adder #(.W(41)) u_final (
        .a(result41),
        .b(final_b),
        .cin(sub_final),
        .s(final_sum),
        .cout()
    );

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
            S         <= 32'sd0;
            R         <= 32'sd0;
            q         <= 16'd0;
            q_prev    <= 1'b0;
            out_valid <= 1'b0;
            Result    <= 40'sd0;
        end else begin
            out_valid <= 1'b0;
            case (state)
                IDLE: begin
                    // E0: capture only, initialize the eight CALC steps.
                    if (in_valid) begin
                        op_r   <= op;
                        a_r    <= A;
                        b_r    <= B;
                        S      <= {{16{A[15]}}, A};
                        q      <= B;
                        R      <= 32'sd0;
                        q_prev <= 1'b0;
                        cnt    <= 3'd0;
                        state  <= CALC;
                    end
                end
                CALC: begin
                    // E1 through E8: the last group is also stored into R.
                    R      <= D;
                    S      <= S << 2;
                    q      <= q >> 2;
                    q_prev <= q[1];
                    if (cnt == 3'd7)
                        state <= DONE;
                    else
                        cnt <= cnt + 3'd1;
                end
                DONE: begin
                    // E9: Result updates once for every operation, including CLR.
                    case (op_r)
                        2'b00: Result <= {{8{R[31]}}, R};
                        2'b01, 2'b10: begin
                            case (final_sum[40:39])
                                2'b01: Result <= {1'b0, {39{1'b1}}};
                                2'b10: Result <= {1'b1, {39{1'b0}}};
                                default: Result <= final_sum[39:0];
                            endcase
                        end
                        2'b11: Result <= 40'sd0;
                    endcase
                    out_valid <= 1'b1;
                    state     <= IDLE;
                end
                default: state <= IDLE;
            endcase
        end
    end

endmodule
