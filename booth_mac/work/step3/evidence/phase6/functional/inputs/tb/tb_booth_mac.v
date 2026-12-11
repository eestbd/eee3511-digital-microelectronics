`timescale 1ns/1ps
// Project #3 Part 2 common functional TB (Verilog-2005).
// Golden and assertions use only the DUT's fixed external interface.
// This file is shared unchanged across future optimization steps.
// Compile without DUMP for the full suite. -DDUMP and +WAVE_ONLY select
// a short lecture protocol waveform; no internal signal is used by the checks.
module tb_booth_mac;
    reg clk;
    reg rst_n, in_valid;
    reg [1:0] op;
    reg signed [15:0] A, B;
    wire out_valid;
    wire signed [39:0] Result;

    booth_mac_seq dut (
        .clk(clk), .rst_n(rst_n), .in_valid(in_valid),
        .op(op), .A(A), .B(B), .out_valid(out_valid), .Result(Result)
    );

    localparam signed [40:0] MAX40 =  41'sd549755813887;
    localparam signed [40:0] MIN40 = -41'sd549755813888;
    localparam [31:0] RANDOM_SEED = 32'h13579BDF;
    localparam integer RANDOM_N = 2000;
    localparam integer FULL_PLAN = 34045;
    localparam integer WAVE_PLAN = 31;

    reg signed [39:0] ref_result;
    integer n_pass, n_fail, n_timeout;
    integer n_requests, n_completed, n_observed, n_op_pass, n_aborted;
    integer n_edges, n_async, n_literals, n_latency, n_extra, n_groups;
    integer n_b2b, n_busy;
    integer n_random, random_op_count [0:3];
    integer random_sign_count [0:3];
    integer random_zero;
    integer seed, k, i, j;
    reg [1:0] op_rand;
    reg signed [15:0] a_rand, b_rand;
    reg signed [15:0] limits [0:4];
    time last_accept;
    reg have_last_accept;
    integer wave_only;

    integer g_req, g_comp, g_obs, g_op_pass, g_abort;
    integer g_edge, g_async, g_literal, g_latency, g_fail;

    initial clk = 1'b0;
    always #5 clk = ~clk;

    // Independent arithmetic oracle, not Booth recoding or a DUT carry network.
    // All additions/subtractions and signed comparisons have explicit widths.
    function signed [39:0] golden;
        input [1:0] t_op;
        input signed [15:0] t_a, t_b;
        input signed [39:0] previous;
        reg signed [31:0] a32, b32, product_ref;
        reg signed [40:0] product41, previous41, wide_ref;
        begin
            a32 = {{16{t_a[15]}}, t_a};
            b32 = {{16{t_b[15]}}, t_b};
            product_ref = a32 * b32;
            product41 = {{9{product_ref[31]}}, product_ref};
            previous41 = {previous[39], previous};
            case (t_op)
                2'b00: wide_ref = product41;
                2'b01: wide_ref = previous41 + product41;
                2'b10: wide_ref = previous41 - product41;
                2'b11: wide_ref = 41'sd0;
                default: wide_ref = 41'bx;
            endcase
            if (^wide_ref === 1'bx)
                golden = 40'bx;
            else if (wide_ref > MAX40)
                golden = MAX40[39:0];
            else if (wide_ref < MIN40)
                golden = MIN40[39:0];
            else
                golden = wide_ref[39:0];
        end
    endfunction

    // Each pair check counts once: signed data + valid, including X/Z rejection.
    task check;
        input integer gid, edge_id;
        input [1:0] req_op;
        input signed [15:0] req_a, req_b;
        input signed [39:0] expected;
        input expected_valid;
        begin
            if ((^Result === 1'bx) || (^expected === 1'bx) ||
                (out_valid !== expected_valid) || (Result !== expected)) begin
                n_fail = n_fail + 1;
                $display("FAIL PAIR T-%02d edge=%0d time_ns=%0d req_op=%b req_A=%0d req_B=%0d driven_valid=%b driven_op=%b driven_A=%0d driven_B=%0d actual=%0d expected=%0d out_valid=%b expected_valid=%b",
                         gid, edge_id, $time, req_op, req_a, req_b,
                         in_valid, op, A, B, Result, expected, out_valid, expected_valid);
                if (expected_valid && out_valid !== 1'b1) begin
                    n_timeout = n_timeout + 1;
                    $display("TIMEOUT T-%02d E9 completion missing op=%b A=%0d B=%0d",
                             gid, req_op, req_a, req_b);
                end
            end else
                n_pass = n_pass + 1;
        end
    endtask

    task sample_edge;
        input integer gid, edge_id;
        input [1:0] req_op;
        input signed [15:0] req_a, req_b;
        input signed [39:0] expected;
        input expected_valid;
        begin
            @(posedge clk); #1;
            n_edges = n_edges + 1;
            check(gid, edge_id, req_op, req_a, req_b, expected, expected_valid);
        end
    endtask

    task expect_literal;
        input integer gid;
        input [8*48-1:0] label;
        input signed [39:0] expected;
        reg ok;
        begin
            n_literals = n_literals + 1;
            ok = ((^Result !== 1'bx) && (^ref_result !== 1'bx) &&
                  (Result === expected) && (ref_result === expected) &&
                  (out_valid === 1'b1));
            if (ok) begin
                n_pass = n_pass + 1;
                $display("LITERAL T-%02d %0s actual=%0d expected=%0d PASS",
                         gid, label, Result, expected);
            end else begin
                n_fail = n_fail + 1;
                $display("FAIL LITERAL T-%02d %0s actual=%0d golden=%0d expected=%0d valid=%b",
                         gid, label, Result, ref_result, expected, out_valid);
            end
        end
    endtask

    task extra_check;
        input integer gid;
        input [8*64-1:0] label;
        input ok;
        begin
            n_extra = n_extra + 1;
            if (ok === 1'b1) begin
                n_pass = n_pass + 1;
                $display("EXTRA T-%02d %0s PASS", gid, label);
            end else begin
                n_fail = n_fail + 1;
                $display("FAIL EXTRA T-%02d %0s", gid, label);
            end
        end
    endtask

    // Return after E9 sample, so the next run_op drives at the following
    // falling edge and is accepted exactly at E10 (not E11).
    task run_op;
        input integer gid;
        input [1:0] t_op;
        input signed [15:0] t_a, t_b;
        input poison_busy;
        integer edge_id, fail_before;
        reg signed [39:0] held, next_ref;
        time accept_sample, complete_sample;
        begin
            fail_before = n_fail;
            held = ref_result;
            next_ref = golden(t_op, t_a, t_b, held);
            @(negedge clk);
            op = t_op; A = t_a; B = t_b; in_valid = 1'b1;
            n_requests = n_requests + 1;
            sample_edge(gid, 0, t_op, t_a, t_b, held, 1'b0);
            accept_sample = $time;
            if (have_last_accept && (accept_sample - last_accept == 100)) begin
                n_b2b = n_b2b + 1;
                if (gid == 6 || wave_only)
                    $display("PROTOCOL B2B T-%02d previous_E0_ns=%0d next_E0_ns=%0d interval_ns=%0d",
                             gid, last_accept - 1, accept_sample - 1, accept_sample - last_accept);
            end
            last_accept = accept_sample; have_last_accept = 1'b1;

            for (edge_id = 1; edge_id <= 9; edge_id = edge_id + 1) begin
                @(negedge clk);
                if (poison_busy) begin
                    // Distinct input values throughout E1..E9, including DONE.
                    in_valid = 1'b1;
                    op = edge_id[1:0];
                    A = 16'sd1000 + edge_id;
                    B = -16'sd200 - edge_id;
                    n_busy = n_busy + 1;
                end else
                    in_valid = 1'b0;
                if (edge_id < 9)
                    sample_edge(gid, edge_id, t_op, t_a, t_b, held, 1'b0);
                else
                    sample_edge(gid, edge_id, t_op, t_a, t_b, next_ref, 1'b1);
            end
            complete_sample = $time;
            n_completed = n_completed + 1;
            if (out_valid === 1'b1)
                n_observed = n_observed + 1;
            // Update expected history from the golden value only.
            ref_result = next_ref;
            n_latency = n_latency + 1;
            if ((complete_sample - accept_sample) == 90)
                n_pass = n_pass + 1;
            else begin
                n_fail = n_fail + 1;
                $display("FAIL LATENCY T-%02d op=%b A=%0d B=%0d actual_interval_ns=%0d expected=90",
                         gid, t_op, t_a, t_b, complete_sample - accept_sample);
            end
            if (gid == 6 || wave_only)
                $display("PROTOCOL T-%02d op=%b A=%0d B=%0d E0_ns=%0d E9_ns=%0d latency_ns=%0d Result=%0d out_valid=%b",
                         gid, t_op, t_a, t_b, accept_sample - 1, complete_sample - 1,
                         complete_sample - accept_sample, Result, out_valid);
            if (n_fail == fail_before)
                n_op_pass = n_op_pass + 1;
        end
    endtask

    // Idle checks also verify one-cycle out_valid deassertion at E10.
    task idle_hold_cycles;
        input integer gid, cycles;
        integer t;
        begin
            for (t = 0; t < cycles; t = t + 1) begin
                @(negedge clk);
                in_valid = 1'b0;
                op = t[1:0]; A = 16'sd321 + t; B = -16'sd456 - t;
                sample_edge(gid, 10 + t, op, A, B, ref_result, 1'b0);
            end
        end
    endtask

    // Start a request, sample through its designated CALC edge, then abort
    // before the next rising edge. The oracle history is not advanced.
    task abort_request;
        input integer gid, last_edge;
        input [1:0] t_op;
        input signed [15:0] t_a, t_b;
        integer t;
        begin
            @(negedge clk);
            in_valid = 1'b1; op = t_op; A = t_a; B = t_b;
            n_requests = n_requests + 1;
            sample_edge(gid, 0, t_op, t_a, t_b, ref_result, 1'b0);
            for (t = 1; t <= last_edge; t = t + 1) begin
                @(negedge clk); in_valid = 1'b0;
                sample_edge(gid, t, t_op, t_a, t_b, ref_result, 1'b0);
            end
            n_aborted = n_aborted + 1;
            $display("ABORT T-%02d after_E%0d op=%b A=%0d B=%0d held=%0d",
                     gid, last_edge, t_op, t_a, t_b, ref_result);
        end
    endtask

    // Assert and check between edges. Sample the first posedge after
    // off-edge release and eleven more idle edges to exclude stale completion.
    task reset_and_idle;
        input [8*12-1:0] state_label;
        time reset_time;
        reg signed [39:0] old_ref;
        begin
            old_ref = ref_result;
            @(negedge clk);
            in_valid = 1'b0; op = 2'b00; A = 16'sd0; B = 16'sd0;
            #1 rst_n = 1'b0;
            reset_time = $time;
            ref_result = 40'sd0; have_last_accept = 1'b0;
            #1;
            n_async = n_async + 1;
            check(8, -1, 2'b00, 16'sd0, 16'sd0, 40'sd0, 1'b0);
            $display("RESET T-08 %0s prior_golden=%0d assert_ns=%0d async_sample_ns=%0d Result=%0d out_valid=%b",
                     state_label, old_ref, reset_time, $time, Result, out_valid);
            #1 rst_n = 1'b1;
            sample_edge(8, 0, 2'b00, 16'sd0, 16'sd0, ref_result, 1'b0);
            idle_hold_cycles(8, 11);
            $display("RESET T-08 %0s 12 idle samples after release completed", state_label);
        end
    endtask

    task begin_group;
        input integer gid;
        begin
            g_req = n_requests; g_comp = n_completed; g_obs = n_observed;
            g_op_pass = n_op_pass; g_abort = n_aborted; g_edge = n_edges;
            g_async = n_async; g_literal = n_literals; g_latency = n_latency;
            g_fail = n_fail;
            $display("BEGIN T-%02d", gid);
        end
    endtask

    task end_group;
        input integer gid, req, comp, aborts, edges, literals, asyncs;
        reg ok;
        begin
            ok = ((n_requests-g_req == req) && (n_completed-g_comp == comp) &&
                  (n_observed-g_obs == comp) && (n_op_pass-g_op_pass == comp) &&
                  (n_aborted-g_abort == aborts) && (n_edges-g_edge == edges) &&
                  (n_literals-g_literal == literals) && (n_async-g_async == asyncs) &&
                  (n_latency-g_latency == comp) && (n_fail == g_fail));
            n_groups = n_groups + 1;
            $display("COVERAGE T-%02d REQUESTS=%0d/%0d COMPLETED=%0d/%0d OBSERVED=%0d/%0d OP_PASS=%0d/%0d ABORTS=%0d/%0d EDGES=%0d/%0d LITERALS=%0d/%0d ASYNC=%0d/%0d LATENCY=%0d/%0d",
                     gid, n_requests-g_req, req, n_completed-g_comp, comp,
                     n_observed-g_obs, comp, n_op_pass-g_op_pass, comp,
                     n_aborted-g_abort, aborts, n_edges-g_edge, edges,
                     n_literals-g_literal, literals, n_async-g_async, asyncs,
                     n_latency-g_latency, comp);
            if (ok) begin
                n_pass = n_pass + 1;
                $display("GROUP T-%02d PASS", gid);
            end else begin
                n_fail = n_fail + 1;
                $display("FAIL GROUP T-%02d coverage or assertions", gid);
            end
        end
    endtask

    task final_summary;
        reg ok;
        integer plan;
        begin
            plan = wave_only ? WAVE_PLAN : FULL_PLAN;
            if (wave_only)
                ok = (n_requests==2 && n_completed==2 && n_observed==2 && n_op_pass==2 &&
                      n_aborted==0 && n_edges==24 && n_literals==2 && n_async==1 &&
                      n_latency==2 && n_extra==1 && n_groups==0 && n_b2b==1);
            else
                ok = (n_requests==3085 && n_completed==3083 && n_observed==3083 &&
                      n_op_pass==3083 && n_aborted==2 && n_edges==30907 &&
                      n_literals==39 && n_async==4 && n_latency==3083 &&
                      n_extra==3 && n_groups==8 && n_random==RANDOM_N && n_busy==18);
            ok = ok && (n_pass+n_fail == plan-1) && (n_fail==0) && (n_timeout==0);
            if (ok)
                n_pass = n_pass + 1;
            else begin
                n_fail = n_fail + 1;
                $display("FAIL FINAL COVERAGE OR ASSERTIONS");
            end
            $display("TOTAL REQUESTS=%0d COMPLETED=%0d OBSERVED=%0d OP_PASS=%0d ABORTED=%0d",
                     n_requests, n_completed, n_observed, n_op_pass, n_aborted);
            $display("CHECK COUNTS EDGES=%0d ASYNC=%0d LITERALS=%0d LATENCY=%0d EXTRA=%0d GROUPS=%0d",
                     n_edges, n_async, n_literals, n_latency, n_extra, n_groups);
            $display("PROTOCOL COUNTS B2B=%0d BUSY_POISON=%0d", n_b2b, n_busy);
            $display("ASSERTIONS PLANNED=%0d EXECUTED=%0d", plan, n_pass+n_fail);
            $display("PASS %0d  FAIL %0d  TIMEOUT %0d", n_pass, n_fail, n_timeout);
            if (ok && n_pass==plan) begin
                if (wave_only) $display("WAVE SUITE PASS");
                else $display("FULL SUITE PASS");
            end else
                $display("FAIL SUITE");
            $finish;
        end
    endtask

    initial begin
        wave_only = $test$plusargs("WAVE_ONLY");
`ifdef DUMP
        $dumpfile("tb.vcd");
        $dumpvars(0, tb_booth_mac);
`endif
        n_pass=0; n_fail=0; n_timeout=0;
        n_requests=0; n_completed=0; n_observed=0; n_op_pass=0; n_aborted=0;
        n_edges=0; n_async=0; n_literals=0; n_latency=0; n_extra=0; n_groups=0;
        n_b2b=0; n_busy=0; n_random=0; random_zero=0;
        seed=RANDOM_SEED; last_accept=0; have_last_accept=0;
        for (k=0; k<4; k=k+1) begin
            random_op_count[k]=0; random_sign_count[k]=0;
        end
        limits[0]=16'sh8000; limits[1]=16'sh7fff; limits[2]=-16'sd1;
        limits[3]=16'sd0; limits[4]=16'sd1;
        rst_n=1'b1; in_valid=1'b0; op=2'b00; A=16'sd0; B=16'sd0;
        ref_result=40'sd0;
        $display("PLAN MODE=%0d FULL_ASSERTIONS=%0d WAVE_ASSERTIONS=%0d RANDOM_N=%0d SEED=%08h",
                 wave_only, FULL_PLAN, WAVE_PLAN, RANDOM_N, RANDOM_SEED);
        #1 rst_n=1'b0;
        #1; n_async=n_async+1;
        check(0, -1, 2'b00, 16'sd0, 16'sd0, ref_result, 1'b0);
        #1 rst_n=1'b1;
        sample_edge(0, -2, 2'b00, 16'sd0, 16'sd0, ref_result, 1'b0);
        sample_edge(0, -2, 2'b00, 16'sd0, 16'sd0, ref_result, 1'b0);

        if (wave_only) begin
            // Representative lecture example and earliest next acceptance.
            run_op(6, 2'b00, 16'sd3, 16'sd27, 1'b0);
            expect_literal(6, "lecture MUL 3x27", 40'sd81);
            run_op(6, 2'b01, 16'sd2, 16'sd5, 1'b0);
            expect_literal(6, "next MAC at E10", 40'sd91);
            idle_hold_cycles(6, 2);
            extra_check(6, "exact one back-to-back acceptance", n_b2b==1);
            final_summary;
        end else begin
            begin_group(1);
            run_op(1,2'b00,16'sd3,16'sd27,0); expect_literal(1,"lecture MUL 3x27",40'sd81);
            run_op(1,2'b00,16'sd3,16'sd4,0);  expect_literal(1,"starter MUL",40'sd12);
            run_op(1,2'b01,16'sd5,16'sd6,0);  expect_literal(1,"starter MAC",40'sd42);
            run_op(1,2'b10,16'sd2,16'sd2,0);  expect_literal(1,"starter MSUB",40'sd38);
            run_op(1,2'b11,16'sd0,16'sd0,0);  expect_literal(1,"starter CLR",40'sd0);
            run_op(1,2'b00,-16'sd7,16'sd5,0); expect_literal(1,"signed MUL",-40'sd35);
            run_op(1,2'b01,-16'sd2,-16'sd3,0);expect_literal(1,"signed MAC 1",-40'sd29);
            run_op(1,2'b01,16'sd4,-16'sd5,0); expect_literal(1,"signed MAC 2",-40'sd49);
            run_op(1,2'b10,-16'sd2,16'sd3,0); expect_literal(1,"subtract negative",-40'sd43);
            run_op(1,2'b11,16'sd123,-16'sd456,0); expect_literal(1,"CLR ignores operands",40'sd0);
            end_group(1,10,10,0,100,10,0);

            begin_group(2);
            for (i=0; i<5; i=i+1) begin
                for (j=0; j<5; j=j+1) begin
                    run_op(2,2'b00,limits[i],limits[j],0);
                    if (i==0 && j==0) expect_literal(2,"MIN x MIN",40'sd1073741824);
                    if (i==0 && j==1) expect_literal(2,"MIN x MAX",-40'sd1073709056);
                    if (i==2 && j==2) expect_literal(2,"-1 x -1",40'sd1);
                    if (i==3 && j==1) expect_literal(2,"0 x MAX",40'sd0);
                end
            end
            run_op(2,2'b00,16'sh8000,16'sh7fff,0); expect_literal(2,"boundary MUL",-40'sd1073709056);
            run_op(2,2'b01,16'sh7fff,16'sh7fff,0); expect_literal(2,"boundary MAC",-40'sd32767);
            run_op(2,2'b10,16'sh8000,16'sh7fff,0); expect_literal(2,"boundary MSUB",40'sd1073676289);
            run_op(2,2'b01,16'sh8000,16'sh8000,0); expect_literal(2,"boundary MAC MIN",40'sd2147418113);
            run_op(2,2'b10,16'sh7fff,16'sh7fff,0); expect_literal(2,"boundary MSUB MAX",40'sd1073741824);
            run_op(2,2'b11,16'sh8000,16'sh7fff,0); expect_literal(2,"boundary CLR",40'sd0);
            end_group(2,31,31,0,310,10,0);

            begin_group(3);
            run_op(3,2'b11,16'sd0,16'sd0,0);
            for (k=1; k<=512; k=k+1) begin
                run_op(3,2'b01,16'sh8000,16'sh8000,0);
                if (k==511) expect_literal(3,"positive before crossing",40'sd548682072064);
                if (k==512) expect_literal(3,"positive clamp MAX40",MAX40[39:0]);
            end
            run_op(3,2'b10,16'sd1,16'sd1,0); expect_literal(3,"positive recovery MAX40-1",40'sd549755813886);
            end_group(3,514,514,0,5140,3,0);

            begin_group(4);
            run_op(4,2'b11,16'sd0,16'sd0,0);
            for (k=1; k<=513; k=k+1) begin
                run_op(4,2'b10,16'sh8000,16'sh8000,0);
                if (k==512) expect_literal(4,"negative exact MIN40",MIN40[39:0]);
                if (k==513) expect_literal(4,"negative crossing clamp",MIN40[39:0]);
            end
            run_op(4,2'b01,16'sd1,16'sd1,0); expect_literal(4,"negative recovery MIN40+1",-40'sd549755813887);
            end_group(4,515,515,0,5150,3,0);

            begin_group(6);
            // Separate directed back-to-back sequence. One gap isolates
            // the measured four consecutive 10T intervals within this group.
            idle_hold_cycles(6,1);
            k=n_b2b;
            run_op(6,2'b11,16'sd0,16'sd0,0); expect_literal(6,"protocol CLR",40'sd0);
            // Maintain in_valid high E0..E10: E1..E9 are ignored, new E10 is accepted.
            run_op(6,2'b00,16'sd3,16'sd27,1); expect_literal(6,"protocol MUL",40'sd81);
            run_op(6,2'b01,16'sd2,16'sd5,0); expect_literal(6,"protocol MAC",40'sd91);
            run_op(6,2'b10,16'sd2,16'sd3,0); expect_literal(6,"protocol MSUB",40'sd85);
            run_op(6,2'b11,16'sh8000,16'sh7fff,0); expect_literal(6,"protocol CLR final",40'sd0);
            idle_hold_cycles(6,1);
            extra_check(6,"four exact 10T intervals including sustained valid E0..E10",n_b2b-k==4 && n_busy==9);
            end_group(6,5,5,0,52,5,0);

            begin_group(7);
            k=n_busy;
            run_op(7,2'b00,16'sd7,16'sd9,0); expect_literal(7,"busy prime",40'sd63);
            run_op(7,2'b01,16'sd5,-16'sd4,1); expect_literal(7,"busy request unaffected",40'sd43);
            idle_hold_cycles(7,12);
            extra_check(7,"poisoned E1..E9 and no phantom request",n_busy-k==9);
            end_group(7,2,2,0,32,2,0);

            begin_group(8);
            run_op(8,2'b00,16'sd9,16'sd9,0); expect_literal(8,"IDLE prime",40'sd81);
            reset_and_idle("IDLE");
            run_op(8,2'b00,16'sd2,16'sd3,0); expect_literal(8,"IDLE recovery",40'sd6);
            run_op(8,2'b00,16'sd7,16'sd8,0); expect_literal(8,"CALC prime",40'sd56);
            abort_request(8,3,2'b01,16'sd100,16'sd100);
            reset_and_idle("CALC");
            run_op(8,2'b00,16'sd2,16'sd3,0); expect_literal(8,"CALC recovery",40'sd6);
            run_op(8,2'b00,16'sd6,16'sd7,0); expect_literal(8,"DONE prime",40'sd42);
            abort_request(8,8,2'b10,-16'sd8,16'sd9);
            reset_and_idle("DONE");
            run_op(8,2'b00,16'sd2,16'sd3,0); expect_literal(8,"DONE recovery",40'sd6);
            end_group(8,8,6,2,109,6,3);

            begin_group(5);
            $display("RANDOM START seed=%08h requests=%0d", seed, RANDOM_N);
            for (k=0; k<RANDOM_N; k=k+1) begin
                op_rand=$random(seed); a_rand=$random(seed); b_rand=$random(seed);
                n_random=n_random+1;
                random_op_count[op_rand]=random_op_count[op_rand]+1;
                random_sign_count[{a_rand[15],b_rand[15]}]=random_sign_count[{a_rand[15],b_rand[15]}]+1;
                if (a_rand==0 || b_rand==0) random_zero=random_zero+1;
                run_op(5,op_rand,a_rand,b_rand,0);
            end
            idle_hold_cycles(5,12);
            $display("RANDOM END initial_seed=%08h final_seed=%08h count=%0d MUL=%0d MAC=%0d MSUB=%0d CLR=%0d sign00=%0d sign01=%0d sign10=%0d sign11=%0d zero=%0d",
                     RANDOM_SEED, seed, n_random, random_op_count[0], random_op_count[1],
                     random_op_count[2], random_op_count[3], random_sign_count[0],
                     random_sign_count[1], random_sign_count[2], random_sign_count[3], random_zero);
            extra_check(5,"random count and all opcode coverage",
                        n_random==RANDOM_N && random_op_count[0]>0 && random_op_count[1]>0 &&
                        random_op_count[2]>0 && random_op_count[3]>0 &&
                        random_op_count[0]+random_op_count[1]+random_op_count[2]+random_op_count[3]==RANDOM_N);
            end_group(5,2000,2000,0,20012,0,0);
            final_summary;
        end
    end

    initial begin
        #2000000;
        $display("TIMEOUT GLOBAL WATCHDOG: suite exceeded 2,000,000 ns");
        $display("FAIL SUITE WATCHDOG");
        $finish;
    end
endmodule
