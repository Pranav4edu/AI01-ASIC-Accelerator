`timescale 1ns/1ps

// One signed INT8 multiply-accumulate per accepted input pair.
// Fixed 16-pair transaction. Output is held stable until consumed.
module ai01_dot16 (
    input  wire                      clk,
    input  wire                      rst_n,       // synchronous active-low reset
    input  wire                      in_valid,
    output wire                      in_ready,
    input  wire signed [7:0]         q,
    input  wire signed [7:0]         k,
    output reg                       out_valid,
    input  wire                      out_ready,
    output reg signed [23:0]         score
);
    reg [3:0] count;
    reg signed [23:0] accum;
    wire signed [15:0] product = q * k;
    wire signed [23:0] product_ext = {{8{product[15]}}, product};
    wire signed [23:0] next_sum = accum + product_ext;

    assign in_ready = rst_n && !out_valid;

    always @(posedge clk) begin
        if (!rst_n) begin
            count     <= 4'd0;
            accum     <= 24'sd0;
            score     <= 24'sd0;
            out_valid <= 1'b0;
        end else if (out_valid) begin
            if (out_ready)
                out_valid <= 1'b0;
        end else if (in_valid && in_ready) begin
            if (count == 4'd15) begin
                score     <= next_sum;
                out_valid <= 1'b1;
                count     <= 4'd0;
                accum     <= 24'sd0;
            end else begin
                accum     <= next_sum;
                count     <= count + 4'd1;
            end
        end
    end
endmodule
