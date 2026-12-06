`timescale 1ns/1ps

// Project #3, Part 1 — official directed functional testbench (pp.54–55).
module tb_adder4;
    reg clk, rst_n;
    reg [3:0] a, b;
    wire [4:0] y;

    adder4 dut (.clk(clk), .rst_n(rst_n),
                .a(a), .b(b), .y(y));

    initial clk = 1'b0;
    always #5 clk = ~clk;

    initial begin
        $dumpfile("sim/adder4.vcd");
        $dumpvars(0, tb_adder4);

        rst_n = 1'b1; a = 4'd0; b = 4'd0;
        #1 rst_n = 1'b0;
        #2 rst_n = 1'b1;

        @(negedge clk); a = 4'd3; b = 4'd5;
        repeat (2) @(posedge clk); #1;
        if (y !== 5'd8) begin
            $display("FAIL: y=%0d, expected=8", y);
            $finish;
        end
        $display("PASS: 3 + 5 = %0d", y);

        @(negedge clk); a = 4'd15; b = 4'd15;
        repeat (2) @(posedge clk); #1;
        if (y !== 5'd30) begin
            $display("FAIL: y=%0d, expected=30", y);
            $finish;
        end
        $display("PASS: 15 + 15 = %0d", y);

        $display("ALL TESTS PASSED");
        $finish;
    end

    initial begin
        #100;
        $display("FAIL: simulation timeout");
        $finish;
    end
endmodule
