`timescale 1ns/1ps
// Phase 4 Step 0 component evidence only; not part of the synthesized design.
// Expected values use an explicit recoding table (not the encoder equations)
// and unsigned W+1-bit arithmetic (not the DUT's ripple-carry implementation).
module tb_step0_units;
    localparam integer PLANNED_ENCODER = 8;
    localparam integer PLANNED_W32 = 10;
    localparam integer PLANNED_W41 = 10;
    localparam integer PLANNED_TOTAL = PLANNED_ENCODER + PLANNED_W32 + PLANNED_W41;

    reg [2:0] bits;
    wire one, two, neg;
    booth_enc u_enc (.bits(bits), .one(one), .two(two), .neg(neg));

    reg [31:0] a32, b32;
    reg cin32;
    wire [31:0] s32;
    wire cout32;
    adder #(.W(32)) u_adder32 (.a(a32), .b(b32), .cin(cin32), .s(s32), .cout(cout32));

    reg [40:0] a41, b41;
    reg cin41;
    wire [40:0] s41;
    wire cout41;
    adder #(.W(41)) u_adder41 (.a(a41), .b(b41), .cin(cin41), .s(s41), .cout(cout41));

    integer total, passed, failed;
    integer enc_count, w32_count, w41_count;
    reg done;

    task check_encoder;
        input [2:0] pattern;
        input [2:0] flags;
        reg [2:0] actual;
        begin
            bits = pattern;
            #1;
            actual = {one, two, neg};
            total = total + 1;
            enc_count = enc_count + 1;
            if ((^actual === 1'bx) || (^flags === 1'bx) || (actual !== flags)) begin
                failed = failed + 1;
                $display("UNIT ENCODER FAIL bits=%b expected(one,two,neg)=%b actual=%b",
                         pattern, flags, actual);
            end else begin
                passed = passed + 1;
                $display("UNIT ENCODER PASS bits=%b expected(one,two,neg)=%b actual=%b",
                         pattern, flags, actual);
            end
        end
    endtask

    task check_w32;
        input [8*32-1:0] label;
        input [31:0] ai, bi;
        input ci;
        reg [32:0] expected, actual;
        begin
            a32 = ai;
            b32 = bi;
            cin32 = ci;
            // Extend all operands explicitly before the arithmetic.
            expected = {1'b0, ai} + {1'b0, bi} + {{32{1'b0}}, ci};
            #1;
            actual = {cout32, s32};
            total = total + 1;
            w32_count = w32_count + 1;
            if ((^actual === 1'bx) || (^expected === 1'bx) || (actual !== expected)) begin
                failed = failed + 1;
                $display("UNIT RCA32 FAIL case=%0s a=%h b=%h cin=%b expected(cout,s)=%b:%h actual=%b:%h",
                         label, ai, bi, ci, expected[32], expected[31:0], actual[32], actual[31:0]);
            end else begin
                passed = passed + 1;
                $display("UNIT RCA32 PASS case=%0s a=%h b=%h cin=%b expected(cout,s)=%b:%h actual=%b:%h",
                         label, ai, bi, ci, expected[32], expected[31:0], actual[32], actual[31:0]);
            end
        end
    endtask

    task check_w41;
        input [8*32-1:0] label;
        input [40:0] ai, bi;
        input ci;
        reg [41:0] expected, actual;
        begin
            a41 = ai;
            b41 = bi;
            cin41 = ci;
            expected = {1'b0, ai} + {1'b0, bi} + {{41{1'b0}}, ci};
            #1;
            actual = {cout41, s41};
            total = total + 1;
            w41_count = w41_count + 1;
            if ((^actual === 1'bx) || (^expected === 1'bx) || (actual !== expected)) begin
                failed = failed + 1;
                $display("UNIT RCA41 FAIL case=%0s a=%h b=%h cin=%b expected(cout,s)=%b:%h actual=%b:%h",
                         label, ai, bi, ci, expected[41], expected[40:0], actual[41], actual[40:0]);
            end else begin
                passed = passed + 1;
                $display("UNIT RCA41 PASS case=%0s a=%h b=%h cin=%b expected(cout,s)=%b:%h actual=%b:%h",
                         label, ai, bi, ci, expected[41], expected[40:0], actual[41], actual[40:0]);
            end
        end
    endtask

    initial begin
        total = 0;
        passed = 0;
        failed = 0;
        enc_count = 0;
        w32_count = 0;
        w41_count = 0;
        done = 1'b0;
        bits = 3'b000;
        a32 = 32'b0;
        b32 = 32'b0;
        cin32 = 1'b0;
        a41 = 41'b0;
        b41 = 41'b0;
        cin41 = 1'b0;

        $display("UNIT PLAN ENCODER=%0d RCA32=%0d RCA41=%0d TOTAL=%0d",
                 PLANNED_ENCODER, PLANNED_W32, PLANNED_W41, PLANNED_TOTAL);

        // L p.173: {one, two, neg} expected table, all eight patterns.
        check_encoder(3'b000, 3'b000); //  0 (neg must be zero)
        check_encoder(3'b001, 3'b100); // +1
        check_encoder(3'b010, 3'b100); // +1
        check_encoder(3'b011, 3'b010); // +2
        check_encoder(3'b100, 3'b011); // -2
        check_encoder(3'b101, 3'b101); // -1
        check_encoder(3'b110, 3'b101); // -1
        check_encoder(3'b111, 3'b000); //  0 (neg must be zero)

        // First three tests for each width are L p.174.
        check_w32("p174_cin_only",     32'h00000000, 32'h00000000, 1'b1);
        check_w32("p174_all1_plus1", 32'hffffffff, 32'h00000001, 1'b0);
        check_w32("p174_complement", 32'h12345678, ~32'h12345678, 1'b1);
        // Additional deterministic carry / signed bit-pattern boundaries.
        check_w32("zero",             32'h00000000, 32'h00000000, 1'b0);
        check_w32("full_cin_ripple",  32'hffffffff, 32'h00000000, 1'b1);
        check_w32("signed_max_plus1", 32'h7fffffff, 32'h00000001, 1'b0);
        check_w32("signed_min_pair",  32'h80000000, 32'h80000000, 1'b0);
        check_w32("all1_pair_cin",    32'hffffffff, 32'hffffffff, 1'b1);
        check_w32("alternating_cin",  32'h55555555, 32'haaaaaaaa, 1'b1);
        check_w32("middle_carry",     32'h0000ffff, 32'h00000001, 1'b0);

        check_w41("p174_cin_only",     41'h00000000000, 41'h00000000000, 1'b1);
        check_w41("p174_all1_plus1", 41'h1ffffffffff, 41'h00000000001, 1'b0);
        check_w41("p174_complement", 41'h123456789ab, ~41'h123456789ab, 1'b1);
        check_w41("zero",             41'h00000000000, 41'h00000000000, 1'b0);
        check_w41("full_cin_ripple",  41'h1ffffffffff, 41'h00000000000, 1'b1);
        check_w41("signed_max_plus1", 41'h0ffffffffff, 41'h00000000001, 1'b0);
        check_w41("signed_min_pair",  41'h10000000000, 41'h10000000000, 1'b0);
        check_w41("all1_pair_cin",    41'h1ffffffffff, 41'h1ffffffffff, 1'b1);
        check_w41("alternating_cin",  41'h15555555555, 41'h0aaaaaaaaaa, 1'b1);
        check_w41("middle_carry",     41'h000000fffff, 41'h00000000001, 1'b0);

        if ((enc_count != PLANNED_ENCODER) || (w32_count != PLANNED_W32) ||
            (w41_count != PLANNED_W41) || (total != PLANNED_TOTAL) ||
            (passed + failed != total)) begin
            $display("UNIT COVERAGE FAIL expected plan and executed test counts disagree");
        end
        $display("UNIT COUNTS ENCODER=%0d RCA32=%0d RCA41=%0d",
                 enc_count, w32_count, w41_count);
        $display("UNIT SUMMARY PLANNED=%0d EXECUTED=%0d PASS=%0d FAIL=%0d TIMEOUT=0",
                 PLANNED_TOTAL, total, passed, failed);
        if ((enc_count == PLANNED_ENCODER) && (w32_count == PLANNED_W32) &&
            (w41_count == PLANNED_W41) && (total == PLANNED_TOTAL) &&
            (passed == PLANNED_TOTAL) && (failed == 0))
            $display("UNIT SUITE PASS");
        else
            $display("UNIT SUITE FAIL");
        done = 1'b1;
        $finish;
    end

    // A separate wall-clock simulation-time watchdog guards future TB edits.
    initial begin
        #1000;
        if (!done) begin
            $display("UNIT TIMEOUT FAIL no completion by %0t", $time);
            $display("UNIT SUMMARY PLANNED=%0d EXECUTED=%0d PASS=%0d FAIL=%0d TIMEOUT=1",
                     PLANNED_TOTAL, total, passed, failed);
            $display("UNIT SUITE FAIL");
            $finish;
        end
    end
endmodule
