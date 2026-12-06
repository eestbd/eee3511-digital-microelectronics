// ============================================================================
// Testbench for booth_mac_seq  --  SKELETON
//   Provided : clock, reset, DUT, run_op task, compare and PASS/FAIL count
//   You write: the golden model (task golden) and the tests (TODO below)
//   "*" and "+" are allowed in this file only (it is not hardware).
// ============================================================================
`timescale 1ns/1ps
module tb_booth_mac;

    reg                clk = 1'b0;
    reg                rst_n;
    reg                in_valid;
    reg         [1:0]  op;
    reg  signed [15:0] A, B;
    wire               out_valid;
    wire signed [39:0] Result;

    reg  signed [39:0] ref_result;     // expected Result (golden model)
    integer            n_pass, n_fail, k;

    // ------------------------------------------------------------------
    // DUT
    // ------------------------------------------------------------------
    booth_mac_seq dut (
        .clk(clk), .rst_n(rst_n), .in_valid(in_valid), .op(op),
        .A(A), .B(B), .out_valid(out_valid), .Result(Result)
    );

    // clock: 10 ns period (simulation only; the real period is set in the sdc)
    always #5 clk = ~clk;

    // ------------------------------------------------------------------
    // Golden model
    // TODO: update ref_result for one operation (t_op, t_a, t_b):
    //       MUL, MAC, MSUB, CLR, and saturation to the 40-bit signed range
    // ------------------------------------------------------------------
    task golden(input [1:0] t_op, input signed [15:0] t_a, input signed [15:0] t_b);
        begin
            // TODO
        end
    endtask

    // ------------------------------------------------------------------
    // Compare Result with ref_result
    // ------------------------------------------------------------------
    task check(input [1:0] t_op, input signed [15:0] t_a, input signed [15:0] t_b);
        begin
            if (Result === ref_result)
                n_pass = n_pass + 1;
            else begin
                n_fail = n_fail + 1;
                $display("FAIL op=%b A=%0d B=%0d : Result=%0d expected=%0d",
                         t_op, t_a, t_b, Result, ref_result);
            end
        end
    endtask

    // ------------------------------------------------------------------
    // Run one operation: drive in_valid for one cycle, wait for out_valid
    // ------------------------------------------------------------------
    task run_op(input [1:0] t_op, input signed [15:0] t_a, input signed [15:0] t_b);
        begin
            @(negedge clk);
            op = t_op; A = t_a; B = t_b; in_valid = 1'b1;
            @(negedge clk);
            in_valid = 1'b0;
            golden(t_op, t_a, t_b);
            k = 0;
            while (out_valid !== 1'b1 && k < 20) begin
                @(negedge clk);
                k = k + 1;
            end
            if (out_valid !== 1'b1) begin
                n_fail = n_fail + 1;
                $display("TIMEOUT op=%b A=%0d B=%0d : no out_valid", t_op, t_a, t_b);
            end else
                check(t_op, t_a, t_b);
        end
    endtask

    // ------------------------------------------------------------------
    // Test sequence
    // ------------------------------------------------------------------
    initial begin
`ifdef DUMP
        $dumpfile("tb.vcd");              // waveform only with: iverilog -DDUMP ...
        $dumpvars(0, tb_booth_mac);
`endif
        n_pass = 0; n_fail = 0;
        rst_n = 1'b0; in_valid = 1'b0; op = 2'b00; A = 16'sd0; B = 16'sd0;
        ref_result = 40'sd0;
        repeat (3) @(negedge clk);
        rst_n = 1'b1;

        // example operations (expected values come from YOUR golden model)
        run_op(2'b00, 16'sd3, 16'sd4);      // MUL  : R = 3 x 4
        run_op(2'b01, 16'sd5, 16'sd6);      // MAC  : R = R + 5 x 6
        run_op(2'b10, 16'sd2, 16'sd2);      // MSUB : R = R - 2 x 2
        run_op(2'b11, 16'sd0, 16'sd0);      // CLR  : R = 0

        // TODO: directed tests  (boundary values: -32768, 32767, -1, 0, ...)
        // TODO: saturation tests (accumulate until R goes past the 40-bit range)
        // TODO: Result must stay the same while in_valid = 0
        // TODO: random tests with $random (thousands of operations)
        // The next two cannot use run_op: drive in_valid / rst_n yourself
        // TODO: inputs during CALC / DONE are ignored
        //       (e.g. keep in_valid = 1 with new A, B until out_valid)
        // TODO: reset in the middle of an operation

        $display("PASS %0d  FAIL %0d", n_pass, n_fail);
        $finish;
    end

endmodule
