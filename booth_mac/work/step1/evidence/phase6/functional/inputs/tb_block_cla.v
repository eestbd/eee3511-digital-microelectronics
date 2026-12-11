`timescale 1ns/1ps
// Step 1 Block CLA independent adder unit verification (Verilog-2005).
// This testbench exercises only the public adder interface. Its reference
// calculation is an explicitly widened behavioral unsigned addition;
// it does not inspect any CLA implementation detail or reuse its carry logic.
// W1..W7: exhaustive all a,b,cin. Larger widths: 18 directed + 2*W
// carry-crossing tests + 512 deterministic random vectors per width.
// W8..11, W32..35 and W40..43 cover each partial-last-block width 0/1/2/3.
module cla_width_test #(
    parameter integer W = 1
) (
    output reg done,
    output [31:0] planned_count,
    output reg [31:0] checks,
    output reg [31:0] passes,
    output reg [31:0] fails
);
    localparam integer RANDOM_N = 512;
    localparam integer FIXED_N = 18;
    localparam integer PLANNED = (W <= 7) ? (1 << (2*W+1)) : FIXED_N + 2*W + RANDOM_N;
    localparam [31:0] INITIAL_SEED = 32'hC1A047A5 ^ W;
    localparam [W-1:0] ZERO = {W{1'b0}};
    localparam [W-1:0] ONE = {{(W-1){1'b0}}, 1'b1};
    localparam [W-1:0] ALL = {W{1'b1}};
    localparam [W-1:0] SIGN_MIN = {1'b1,{(W-1){1'b0}}};
    localparam [W-1:0] SIGN_MAX = {1'b0,{(W-1){1'b1}}};

    reg [W-1:0] a, b;
    reg cin;
    wire [W-1:0] s;
    wire cout;
    adder #(.W(W)) dut (.a(a), .b(b), .cin(cin), .s(s), .cout(cout));

    assign planned_count = PLANNED;

    reg [31:0] rng_state, raw_hi, raw_lo;
    reg [W-1:0] alt, carry_pattern, ra, rb;
    integer ai, bi, ci, k;
    integer directed_checks, boundary_checks, random_checks, exhaustive_checks;

    // Explicit local unsigned xorshift32; deterministic independent state
    // per W. This avoids a simulator-wide RNG and order-dependent seed races.
    function [31:0] xorshift32;
        input [31:0] old_state;
        reg [31:0] x;
        begin
            x = old_state;
            x = x ^ (x << 13);
            x = x ^ (x >> 17);
            x = x ^ (x << 5);
            xorshift32 = x;
        end
    endfunction

    task check;
        input [8*32-1:0] label;
        input [W-1:0] va, vb;
        input vc;
        reg [W:0] expected, actual;
        begin
            a = va;
            b = vb;
            cin = vc;
            // No signed interpretation or accidental W-bit truncation.
            // The oracle includes carry beyond the most-significant bit.
            expected = {1'b0, va} + {1'b0, vb} + {{W{1'b0}}, vc};
            #1;
            actual = {cout, s};
            checks = checks + 1;
            if ((^actual === 1'bx) || (^expected === 1'bx) || (actual !== expected)) begin
                fails = fails + 1;
                $display("CLA UNIT FAIL W=%0d label=%0s check=%0d a=%h b=%h cin=%b expected=%h actual=%h",
                    W, label, checks, va, vb, vc, expected, actual);
            end else begin
                passes = passes + 1;
            end
        end
    endtask

    initial begin
        done = 1'b0;
        checks = 0;
        passes = 0;
        fails = 0;
        directed_checks = 0;
        boundary_checks = 0;
        random_checks = 0;
        exhaustive_checks = 0;
        rng_state = INITIAL_SEED;
        a = ZERO;
        b = ZERO;
        cin = 1'b0;
        alt = ZERO;
        for (k = 0; k < W; k = k + 1)
            alt[k] = (k % 2 == 0);

        if (W <= 7) begin
            for (ai = 0; ai < (1 << W); ai = ai + 1)
                for (bi = 0; bi < (1 << W); bi = bi + 1)
                    for (ci = 0; ci < 2; ci = ci + 1) begin
                        check("exhaustive", ai, bi, ci[0]);
                        exhaustive_checks = exhaustive_checks + 1;
                    end
        end else begin
            check("zero",              ZERO, ZERO, 1'b0);
            check("zero-cin",          ZERO, ZERO, 1'b1);
            check("all-ones",          ALL, ZERO, 1'b0);
            check("carry-through-cin", ALL, ZERO, 1'b1);
            check("carry-through-one", ALL, ONE, 1'b0);
            check("all-plus-all",      ALL, ALL, 1'b0);
            check("all-plus-all-cin",  ALL, ALL, 1'b1);
            check("all-plus-one-cin",  ALL, ONE, 1'b1);
            check("signed-max-plus1",  SIGN_MAX, ONE, 1'b0);
            check("signed-max-cin",    SIGN_MAX, ZERO, 1'b1);
            check("signed-min-pair",   SIGN_MIN, SIGN_MIN, 1'b0);
            check("signed-min-cin",    SIGN_MIN, SIGN_MIN, 1'b1);
            check("signed-max-pair",   SIGN_MAX, SIGN_MAX, 1'b0);
            check("signed-extremes",   SIGN_MIN, SIGN_MAX, 1'b1);
            check("complement-no-cin", alt, ~alt, 1'b0);
            check("complement-cin",    alt, ~alt, 1'b1);
            check("alternating-pair",  alt, alt, 1'b0);
            check("alternating-cin",   ~alt, ~alt, 1'b1);
            directed_checks = checks;

            // A prefix of k LSB ones has to propagate a carry across every
            // lower bit, including each 4-bit boundary and the terminal
            // partial block. k=W checks carry-out beyond the last valid bit.
            for (k = 1; k <= W; k = k + 1) begin
                carry_pattern = ALL >> (W-k);
                check("prefix-carry-one", carry_pattern, ONE, 1'b0);
                boundary_checks = boundary_checks + 1;
                check("prefix-carry-cin", carry_pattern, ZERO, 1'b1);
                boundary_checks = boundary_checks + 1;
            end

            // Two 32-bit local draws per operand, to cover up to W=43
            // (rather than accidentally restricting wide operands to W<=32).
            for (k = 0; k < RANDOM_N; k = k + 1) begin
                rng_state = xorshift32(rng_state); raw_hi = rng_state;
                rng_state = xorshift32(rng_state); raw_lo = rng_state;
                ra = {raw_hi,raw_lo};
                rng_state = xorshift32(rng_state); raw_hi = rng_state;
                rng_state = xorshift32(rng_state); raw_lo = rng_state;
                rb = {raw_hi,raw_lo};
                rng_state = xorshift32(rng_state);
                check("random", ra, rb, rng_state[0]);
                random_checks = random_checks + 1;
            end
        end

        $display("CLA WIDTH W=%0d REM=%0d PLANNED=%0d EXECUTED=%0d PASS=%0d FAIL=%0d EXHAUST=%0d DIRECTED=%0d BOUNDARY=%0d RANDOM=%0d INITIAL_SEED=%08h FINAL_SEED=%08h",
            W, W%4, PLANNED, checks, passes, fails, exhaustive_checks,
            directed_checks, boundary_checks, random_checks, INITIAL_SEED, rng_state);

        if (W <= 7) begin
            if ((exhaustive_checks != PLANNED) || (directed_checks != 0) ||
                (boundary_checks != 0) || (random_checks != 0)) begin
                $display("CLA WIDTH COUNT FAIL W=%0d", W);
                fails = fails + 1;
            end
        end else begin
            if ((exhaustive_checks != 0) || (directed_checks != FIXED_N) ||
                (boundary_checks != 2*W) || (random_checks != RANDOM_N)) begin
                $display("CLA WIDTH COUNT FAIL W=%0d", W);
                fails = fails + 1;
            end
        end
        done = 1'b1;
    end
endmodule

module tb_block_cla;
    localparam integer N = 19;
    localparam integer TOTAL_PLANNED = 50724;
    wire [N-1:0] done;
    wire [31:0] planned [0:N-1];
    wire [31:0] checks [0:N-1];
    wire [31:0] passes [0:N-1];
    wire [31:0] fails [0:N-1];

    cla_width_test #(.W(1)) u_w1 (.done(done[0]), .planned_count(planned[0]),
        .checks(checks[0]), .passes(passes[0]), .fails(fails[0]));
    cla_width_test #(.W(2)) u_w2 (.done(done[1]), .planned_count(planned[1]),
        .checks(checks[1]), .passes(passes[1]), .fails(fails[1]));
    cla_width_test #(.W(3)) u_w3 (.done(done[2]), .planned_count(planned[2]),
        .checks(checks[2]), .passes(passes[2]), .fails(fails[2]));
    cla_width_test #(.W(4)) u_w4 (.done(done[3]), .planned_count(planned[3]),
        .checks(checks[3]), .passes(passes[3]), .fails(fails[3]));
    cla_width_test #(.W(5)) u_w5 (.done(done[4]), .planned_count(planned[4]),
        .checks(checks[4]), .passes(passes[4]), .fails(fails[4]));
    cla_width_test #(.W(6)) u_w6 (.done(done[5]), .planned_count(planned[5]),
        .checks(checks[5]), .passes(passes[5]), .fails(fails[5]));
    cla_width_test #(.W(7)) u_w7 (.done(done[6]), .planned_count(planned[6]),
        .checks(checks[6]), .passes(passes[6]), .fails(fails[6]));
    cla_width_test #(.W(8)) u_w8 (.done(done[7]), .planned_count(planned[7]),
        .checks(checks[7]), .passes(passes[7]), .fails(fails[7]));
    cla_width_test #(.W(9)) u_w9 (.done(done[8]), .planned_count(planned[8]),
        .checks(checks[8]), .passes(passes[8]), .fails(fails[8]));
    cla_width_test #(.W(10)) u_w10 (.done(done[9]), .planned_count(planned[9]),
        .checks(checks[9]), .passes(passes[9]), .fails(fails[9]));
    cla_width_test #(.W(11)) u_w11 (.done(done[10]), .planned_count(planned[10]),
        .checks(checks[10]), .passes(passes[10]), .fails(fails[10]));
    cla_width_test #(.W(32)) u_w32 (.done(done[11]), .planned_count(planned[11]),
        .checks(checks[11]), .passes(passes[11]), .fails(fails[11]));
    cla_width_test #(.W(33)) u_w33 (.done(done[12]), .planned_count(planned[12]),
        .checks(checks[12]), .passes(passes[12]), .fails(fails[12]));
    cla_width_test #(.W(34)) u_w34 (.done(done[13]), .planned_count(planned[13]),
        .checks(checks[13]), .passes(passes[13]), .fails(fails[13]));
    cla_width_test #(.W(35)) u_w35 (.done(done[14]), .planned_count(planned[14]),
        .checks(checks[14]), .passes(passes[14]), .fails(fails[14]));
    cla_width_test #(.W(40)) u_w40 (.done(done[15]), .planned_count(planned[15]),
        .checks(checks[15]), .passes(passes[15]), .fails(fails[15]));
    cla_width_test #(.W(41)) u_w41 (.done(done[16]), .planned_count(planned[16]),
        .checks(checks[16]), .passes(passes[16]), .fails(fails[16]));
    cla_width_test #(.W(42)) u_w42 (.done(done[17]), .planned_count(planned[17]),
        .checks(checks[17]), .passes(passes[17]), .fails(fails[17]));
    cla_width_test #(.W(43)) u_w43 (.done(done[18]), .planned_count(planned[18]),
        .checks(checks[18]), .passes(passes[18]), .fails(fails[18]));

    integer i, widths_pass;
    integer planned_total, executed_total, pass_total, fail_total;

    initial begin
        $display("CLA UNIT PLAN WIDTHS=19 PLANNED=50724 EXHAUSTIVE_WIDTHS=1..7 RANDOM_PER_LARGE_WIDTH=512 BASE_SEED=c1a047a5");
        wait ((&done) === 1'b1);
        #1;
        widths_pass = 0;
        planned_total = 0;
        executed_total = 0;
        pass_total = 0;
        fail_total = 0;
        for (i = 0; i < N; i = i + 1) begin
            planned_total = planned_total + planned[i];
            executed_total = executed_total + checks[i];
            pass_total = pass_total + passes[i];
            fail_total = fail_total + fails[i];
            if (((^planned[i]) !== 1'bx) && (checks[i] === planned[i]) &&
                (passes[i] === planned[i]) && (fails[i] === 32'd0))
                widths_pass = widths_pass + 1;
        end
        $display("CLA UNIT SUMMARY PLANNED=%0d EXECUTED=%0d PASS=%0d FAIL=%0d TIMEOUT=0 WIDTHS_PASS=%0d WIDTHS_TOTAL=%0d",
            planned_total, executed_total, pass_total, fail_total, widths_pass, N);
        if ((planned_total === TOTAL_PLANNED) && (executed_total === TOTAL_PLANNED) &&
            (pass_total === TOTAL_PLANNED) && (fail_total === 0) && (widths_pass === N))
            $display("CLA UNIT SUITE PASS");
        else
            $display("CLA UNIT SUITE FAIL");
        $finish;
    end

    // Maximum per-width check count: 32768, each with #1; all modules run
    // concurrently. Independent 100000 ns time limit catches a hung test.
    initial begin
        #100000;
        $display("CLA UNIT TIMEOUT at %0t, width_done=%b", $time, done);
        $display("CLA UNIT SUITE FAIL");
        $finish;
    end
endmodule
