// Project #3, Part 1 — registered 4-bit adder
// Reference: Project#3 lecture, p.47.
module adder4 (
    input clk,
    input rst_n,
    input [3:0] a,
    input [3:0] b,
    output reg [4:0] y
);
    reg [3:0] a_reg, b_reg;
    wire [4:0] sum;

    assign sum = {1'b0, a_reg} + {1'b0, b_reg};

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            a_reg <= 4'd0;
            b_reg <= 4'd0;
            y <= 5'd0;
        end else begin
            a_reg <= a;
            b_reg <= b;
            y <= sum;
        end
    end
endmodule
