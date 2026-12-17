// Testbench: 48 kHz / 24-bit I2S in 32-bit slots (BCLK = MCLK/16): left a 1 kHz sine at -3 dBFS, right a 1.7 kHz
// sine at -9 dBFS (so crossfeed and width have something to mix), through dac_top.
//   +dump=<file>    every modulator tick after reset: the left modulator's input and output bit (check_gateware.py)
//   +fxdump=<file>  every sample the effects engine ran: its inputs and outputs (check_fx.py)
//   +effect=N +bass=B +treble=T  the effect and tone settings (forced on the control registers)
//   +ms=M           simulated time (default 12 ms)
`timescale 1ns/1ps
module tb;
    reg clk = 0, cclk = 0;
    always #10.1725 clk = ~clk;          // 49.152 MHz
    always #41.6667 cclk = ~cclk;        // 12 MHz control clock (SB_HFOSC / 4 on the chip)
    reg [3:0] dv = 0;
    always @(posedge clk) dv <= dv + 1'b1;
    wire bclk = dv[3];                   // 3.072 MHz = 64 fs
    reg [5:0] b = 6'd63;
    reg lrck = 1, data = 0;
    integer f = 0;
    reg signed [23:0] sl = 0, sr = 0;
    real amp_l, amp_r;
    initial begin amp_l = 0.70795 * 8388607.0; amp_r = 0.35481 * 8388607.0; end
    reg [5:0] nb;
    reg [31:0] word_l = 0, word_r = 0;
    integer p;
    // I2S: LRCK low = left; MSB one BCLK after the LRCK edge; bits change on the falling edge
    always @(negedge bclk) begin
        nb = b + 6'd1;
        b <= nb;
        if (nb == 6'd0) begin
            f = f + 1;
            sl = $rtoi(amp_l * $sin(2.0 * 3.14159265358979 * 1000.0 * f / 48000.0));
            sr = $rtoi(amp_r * $sin(2.0 * 3.14159265358979 * 1700.0 * f / 48000.0));
            word_l = {sl, 8'h00};
            word_r = {sr, 8'h00};
        end
        p = nb & 6'd31;
        lrck <= nb[5];
        data <= (p == 0) ? 1'b0 : (nb[5] ? word_r[32 - p] : word_l[32 - p]);
    end
    wire div_clr_n, osc44_en, osc48_en, ds_lp, ds_ln, ds_rp, ds_rn, mute_n, br_mclk;
    wire led_usb_k, led_coax_k, led_opt_k, led_44k, led_48k, led_x1, led_x2, led_x4, led_x8, uart_tx;
    dac_top #(.FAST(1)) dut (
        .clk(clk), .clk_ctl_sim(cclk), .div_clr_n(div_clr_n), .osc44_en(osc44_en), .osc48_en(osc48_en),
        .ds_lp(ds_lp), .ds_ln(ds_ln), .ds_rp(ds_rp), .ds_rn(ds_rn), .mute_n(mute_n),
        .i2s_bclk(bclk), .i2s_lrck(lrck), .i2s_data(data), .br_mclk(br_mclk), .br_fs44(1'b0), .br_mute(1'b1),
        .spdif_coax(1'b0), .spdif_opt(1'b0), .ana_pg(1'b1),
        .led_usb_k(led_usb_k), .led_coax_k(led_coax_k), .led_opt_k(led_opt_k),
        .btn_input(1'b1), .btn_vup(1'b1), .btn_vdn(1'b1),
        .led_44k(led_44k), .led_48k(led_48k), .led_x1(led_x1), .led_x2(led_x2), .led_x4(led_x4),
        .led_x8(led_x8), .uart_tx(uart_tx), .uart_rx(1'b1));
    integer fd, fdx = 0, n = 0, nx = 0, eff = 0, bass = 4, treble = 4, ms = 12;
    reg [1023:0] fn, fnx;
    initial begin
        if (!$value$plusargs("dump=%s", fn)) fn = "bits.txt";
        if (!$value$plusargs("effect=%d", eff)) eff = 0;
        if (!$value$plusargs("bass=%d", bass)) bass = 4;
        if (!$value$plusargs("treble=%d", treble)) treble = 4;
        if (!$value$plusargs("ms=%d", ms)) ms = 12;
        force dut.eff = eff;
        force dut.bass = bass;
        force dut.treble = treble;
        fd = $fopen(fn, "w");
        if ($value$plusargs("fxdump=%s", fnx)) begin
            fdx = $fopen(fnx, "w");
            $fdisplay(fdx, "# effect %0d bass %0d treble %0d j 0", eff, bass, treble);
        end
        #(ms * 1000000.0);
        $display("tb: effect %0d, %0d modulator ticks, %0d effect samples dumped, mute_n %b, div_clr_n %b",
                 eff, n, nx, mute_n, div_clr_n);
        $fclose(fd);
        if (fdx) $fclose(fdx);
        $finish;
    end
    // the left modulator's update happens at the clk_s edge that ends an l_slot cycle: sample its input and output
    // bit mid-cycle
    always @(negedge dut.clk_s) if (dut.l_slot) begin
        $fdisplay(fd, "%0d %0d", dut.u_l, dut.yb_l);
        n = n + 1;
    end
    always @(negedge clk) if (fdx && dut.fx_done && dut.fx_ran) begin
        $fdisplay(fdx, "%0d %0d %0d %0d", dut.u_fx.rf[0], dut.u_fx.xr_h, dut.fy_l, dut.fy_r);
        nx = nx + 1;
    end
endmodule
