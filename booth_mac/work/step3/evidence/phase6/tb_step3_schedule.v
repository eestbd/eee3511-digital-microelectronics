`timescale 1ns/1ps
// Supplemental Step 3 schedule audit, NOT a replacement for the frozen TB.
// Behavioral arithmetic is used here only in the independent reference.
module tb_step3_schedule;
    reg clk, rst_n, in_valid;
    reg [1:0] op;
    reg signed [15:0] A, B;
    wire out_valid;
    wire signed [39:0] Result;
    booth_mac_seq dut (
        .clk(clk), .rst_n(rst_n), .in_valid(in_valid), .op(op),
        .A(A), .B(B), .out_valid(out_valid), .Result(Result)
    );

    localparam [1:0] IDLE=2'd0, CALC=2'd1, DONE=2'd2;
    localparam signed [39:0] MAX40 = 40'sh7fffffffff;
    localparam signed [39:0] MIN40 = 40'sh8000000000;
    localparam integer E0_PLANNED=262144, FULL_PLANNED=1175;
    localparam integer ABORT_PLANNED=2, RESET_PLANNED=3;
    localparam integer SCHEDULE_PLANNED=141192;

    integer e0_count, full_count, abort_count, reset_count, schedule_count, failures;
    integer phase, vector_id;
    integer a_word, digit_code, i, j;
    reg signed [31:0] first_reference;
    reg signed [39:0] reference_result;
    reg signed [40:0] reference_latch;
    reg [31:0] seed, ra, rb;

    function [31:0] xorshift32;
        input [31:0] prior;
        reg [31:0] x;
        begin
            x=prior;
            x=x^(x<<13); x=x^(x>>17); x=x^(x<<5);
            xorshift32=x;
        end
    endfunction

    // Independent algebraic radix-4 reference: d=-2*h+m+l.
    function integer digit_at;
        input [15:0] vb;
        input integer group_index;
        integer h,m,l;
        begin
            h=vb[2*group_index+1]; m=vb[2*group_index];
            if(group_index==0) l=0;
            else l=vb[2*group_index-1];
            digit_at=-2*h+m+l;
        end
    endfunction

    function signed [39:0] saturate;
        input signed [40:0] wide;
        reg signed [40:0] maxi, mini;
        begin
            maxi={MAX40[39],MAX40}; mini={MIN40[39],MIN40};
            if(wide>maxi) saturate=MAX40;
            else if(wide<mini) saturate=MIN40;
            else saturate=wide[39:0];
        end
    endfunction

    task check;
        input [8*32-1:0] label;
        input [63:0] actual, expected;
        begin
            schedule_count=schedule_count+1;
            if(actual!==expected) begin
                failures=failures+1;
                $display("STEP3_SCHEDULE_FAIL vector=%0d edge=%0d label=%0s actual=%h expected=%h",vector_id,phase,label,actual,expected);
                $finish;
            end
        end
    endtask

    // All 12 architectural/observable registers checked at each edge.
    // No DUT expression is used for an expected value.
    task check_regs;
        input [1:0] expected_state;
        input [2:0] expected_cnt;
        input [1:0] expected_op;
        input signed [15:0] expected_a,expected_b;
        input signed [31:0] expected_r,expected_s;
        input [15:0] expected_q;
        input expected_q_prev;
        input signed [40:0] expected_latch;
        input expected_valid;
        input signed [39:0] expected_result;
        begin
            check("state",dut.state,expected_state);
            check("cnt",dut.cnt,expected_cnt);
            check("op_r",dut.op_r,expected_op);
            check("a_r",dut.a_r,expected_a);
            check("b_r",dut.b_r,expected_b);
            check("R",dut.R,expected_r);
            check("S",dut.S,expected_s);
            check("q",dut.q,expected_q);
            check("q_prev",dut.q_prev,expected_q_prev);
            check("final_sum_r",{23'b0,dut.final_sum_r},{23'b0,expected_latch});
            check("out_valid",out_valid,expected_valid);
            check("Result",Result,expected_result);
        end
    endtask

    task step_edge;
        begin
            #1; clk=1'b1; #1; clk=1'b0; #1;
        end
    endtask

    task reset_and_check;
        begin
            // Force a falling reset edge with clock low. No accepting edge.
            rst_n=1'b1; #1; rst_n=1'b0; #1;
            reference_result=40'sd0; reference_latch=41'sd0;
            phase=-1;
            check_regs(IDLE,3'd0,2'd0,16'sd0,16'sd0,32'sd0,32'sd0,
                       16'd0,1'b0,41'sd0,1'b0,40'sd0);
            reset_count=reset_count+1;
            in_valid=1'b0; rst_n=1'b1; #1;
        end
    endtask

    task request;
        input [1:0] requested_op;
        input signed [15:0] va,vb;
        input integer abort_at; // -1 = E9 complete; otherwise abort after this edge
        reg signed [31:0] expected_r, expected_s, part;
        reg [15:0] expected_q;
        reg expected_q_prev;
        reg signed [40:0] product_wide, prev_wide, expected_latch;
        reg signed [39:0] expected_result;
        integer e;
        begin: txn
            vector_id=vector_id+1;
            expected_r=32'sd0;
            expected_s=va;
            expected_q=vb;
            expected_q_prev=1'b0;
            prev_wide={reference_result[39],reference_result};
            // Explicit widening prevents accidental 16-bit multiplication.
            product_wide=va; product_wide=product_wide*vb;
            expected_latch= (requested_op==2'b10) ?
                       prev_wide-product_wide : prev_wide+product_wide;
            case(requested_op)
                2'b00: expected_result=product_wide[39:0];
                2'b01,2'b10: expected_result=saturate(expected_latch);
                default: expected_result=40'sd0;
            endcase
            in_valid=1'b1; op=requested_op; A=va; B=vb;
            // E0..E7: exactly one group result is stored per accepting/CALC edge.
            for(e=0;e<8;e=e+1) begin
                phase=e;
                if(e!=0) begin
                    // Keep valid asserted and perturb input ports while BUSY.
                    op=~requested_op; A=~va; B=~vb;
                end
                part=va; part=part*digit_at(vb,e); part=part<<<(2*e);
                expected_r=expected_r+part;
                expected_s=expected_s<<2;
                expected_q_prev=expected_q[1];
                expected_q=expected_q>>2;
                step_edge;
                check_regs(CALC,e[2:0],requested_op,va,vb,expected_r,expected_s,
                           expected_q,expected_q_prev,reference_latch,1'b0,reference_result);
                if(abort_at==e) begin
                    abort_count=abort_count+1;
                    reset_and_check;
                    disable txn;
                end
            end
            // E8: product hold, final arithmetic capture, no external commit.
            phase=8; step_edge;
            check_regs(DONE,3'd7,requested_op,va,vb,product_wide[31:0],expected_s,
                       expected_q,expected_q_prev,expected_latch,1'b0,reference_result);
            if(abort_at==8) begin
                abort_count=abort_count+1;
                reset_and_check;
                disable txn;
            end
            // E9 exactly: commit only once; asserted BUSY input is ignored.
            phase=9; step_edge;
            check_regs(IDLE,3'd7,requested_op,va,vb,product_wide[31:0],expected_s,
                       expected_q,expected_q_prev,expected_latch,1'b1,expected_result);
            reference_result=expected_result;
            reference_latch=expected_latch;
            full_count=full_count+1;
            // The next invocation accepts immediately (the next edge is E10).
        end
    endtask

    initial begin
        clk=0; rst_n=1; in_valid=0; op=0; A=0; B=0;
        e0_count=0; full_count=0; abort_count=0; reset_count=0;
        schedule_count=0; failures=0; vector_id=0; phase=-2;
        seed=32'h3A17C0DE;
        #1; rst_n=0; #1;

        // Exhaust each 16-bit A encoding against all four E0 digit codes.
        // This is a combinational check; edge-level capture is separate below.
        for(a_word=0;a_word<65536;a_word=a_word+1) begin
            for(digit_code=0;digit_code<4;digit_code=digit_code+1) begin
                A=a_word[15:0]; B={14'b0,digit_code[1:0]};
                first_reference=A;
                first_reference=first_reference*digit_at(B,0);
                #1; e0_count=e0_count+1;
                if(dut.e0_pp!==first_reference) begin
                    failures=failures+1;
                    $display("STEP3_SCHEDULE_FAIL E0 A=%h B[1:0]=%b actual=%h expected=%h",A,B[1:0],dut.e0_pp,first_reference);
                    $finish;
                end
            end
        end
        reset_and_check;

        // Each operation, each first digit code, signed boundary A and B.
        for(i=0;i<4;i=i+1) begin
            request(i[1:0],16'sh8000,16'sh8000,-1);
            request(i[1:0],16'sh7fff,16'sh8001,-1);
            request(i[1:0],16'sh8000,16'sh0002,-1);
            request(i[1:0],16'sh8000,16'shffff,-1);
        end
        for(i=0;i<128;i=i+1) begin
            seed=xorshift32(seed); ra=seed;
            seed=xorshift32(seed); rb=seed;
            request(ra[17:16],ra[15:0],rb[15:0],-1);
        end
        // Reach both saturation bounds by real prior requests; recover from each.
        request(2'b11,16'sd0,16'sd0,-1);
        for(i=0;i<513;i=i+1) request(2'b01,16'sh8000,16'sh8000,-1);
        request(2'b10,16'sh8000,16'sh8000,-1);
        request(2'b11,16'sd0,16'sd0,-1);
        for(i=0;i<513;i=i+1) request(2'b10,16'sh8000,16'sh8000,-1);
        request(2'b01,16'sh8000,16'sh8000,-1);

        // Abort in CALC and in DONE after E8 has stored an uncommitted sum.
        request(2'b01,16'sh8000,16'sh7fff,3);
        request(2'b01,16'sd17,16'sd29,8);
        // The next edge after reset can accept normally, and complete on E9.
        request(2'b01,16'sd19,16'sd31,-1);
        if(e0_count!=E0_PLANNED || full_count!=FULL_PLANNED ||
           abort_count!=ABORT_PLANNED || reset_count!=RESET_PLANNED ||
           schedule_count!=SCHEDULE_PLANNED || failures!=0) begin
            $display("STEP3_SCHEDULE_FAIL count mismatch E0=%0d FULL=%0d ABORT=%0d RESET=%0d SCHEDULE_CHECKS=%0d FAIL=%0d",e0_count,full_count,abort_count,reset_count,schedule_count,failures);
            $finish;
        end
        $display("STEP3_SCHEDULE_SEED INITIAL=3A17C0DE FINAL=%08h RANDOM=128",seed);
        $display("STEP3_SCHEDULE_SUMMARY E0_VECTORS=%0d FULL=%0d ABORT=%0d RESETS=%0d SCHEDULE_CHECKS=%0d FAIL=0 TIMEOUT=0",e0_count,full_count,abort_count,reset_count,schedule_count);
        $display("STEP3_SCHEDULE_PASS");
        $finish;
    end

    initial begin
        #1000000;
        $display("STEP3_SCHEDULE_TIMEOUT");
        $finish;
    end
endmodule
