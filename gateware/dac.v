// FPGA DAC gateware (iCE40UP5K). Numbers (modulator coefficients, halfband taps, volume table) come from
// sim/model.py through the generated include coefs.vh; dsm5 is bit-exact to model.dsm().
//
// clk      MCLK (49.152 / 45.1584 MHz) from the oscillator the control logic powers: the whole datapath.
// cclk     12 MHz from the internal SB_HFOSC (a TB clock in simulation): oscillator select, buttons, mute.
//          It never stops, so switching oscillators (MCLK gone for milliseconds) cannot wedge the control.
// Datapath: I2S (bridge) or S/PDIF (coax / optical) -> volume -> halfband 2x -> CIC3 xR -> 5th-order CIFB
//          delta-sigma at MCLK/8 (128 fs) -> DS_xP / DS_xN -> the 74LVC574 reclock flops (clocked by a 74LVC163
//          MCLK/8 that DIV_CLR_N aligns with this design's phase counter).
`default_nettype none

module dac_top #(parameter FAST = 0) (
    input  wire clk,
`ifndef SYNTHESIS
    input  wire clk_ctl_sim,                   // simulation only: the chip's control clock is the internal SB_HFOSC
`endif
    output reg  div_clr_n,
    output wire osc44_en, osc48_en,
    output reg  ds_lp, ds_ln, ds_rp, ds_rn,
    output wire mute_n,
    input  wire i2s_bclk, i2s_lrck, i2s_data,
    output reg  br_mclk,
    input  wire br_fs44, br_mute,
    input  wire spdif_coax, spdif_opt, ana_pg,
    output wire led_usb_k, led_coax_k, led_opt_k,
    input  wire btn_input, btn_vup, btn_vdn,
    output wire led_44k, led_48k, led_x1, led_x2, led_x4, led_x8,
    output wire uart_tx,
    input  wire uart_rx);
`include "coefs.vh"
    initial begin div_clr_n = 1'b0; ds_lp = 1'b0; ds_ln = 1'b1; ds_rp = 1'b0; ds_rn = 1'b1; br_mclk = 1'b0; end
    // mute / reset / flash timers count the 5.5 ms button tick (cclk in the testbench's FAST mode): narrow counters
    localparam MUTE_BIT = FAST ? 10 : 6;       // 64 ticks: ~0.35 s of mute after any change
    localparam RST_BIT  = FAST ? 6  : 2;       // 4 ticks: ~22 ms of datapath reset after an oscillator switch

    // ------------------------------------------------------------------ control domain (cclk)
    wire cclk;
`ifdef SYNTHESIS
    SB_HFOSC #(.CLKHF_DIV("0b10")) hfosc (.CLKHFPU(1'b1), .CLKHFEN(1'b1), .CLKHF(cclk));
`else
    assign cclk = clk_ctl_sim;
`endif
    reg fam44 = 1'b0;                          // 1: 45.1584 MHz oscillator, 0: 49.152 MHz
    reg [1:0] sel = 2'd0;                      // 0 USB (I2S), 1 coax, 2 optical
    reg [7:0] vol = 8'd0;                      // 0.5 dB steps of attenuation
    reg [MUTE_BIT:0] mc = 0;
    reg [RST_BIT:0] rcc = 0;
    reg [1:0] s_lock = 0, s_w44 = 0, s_w48 = 0, s_fs44 = 0, s_pg = 0;
    reg [1:0] s_j0 = 0, s_j1 = 0, j_seen = 0;
    wire dp_locked, dp_w44, dp_w48;
    wire [1:0] dp_j;
    always @(posedge cclk) begin
        s_lock <= {s_lock[0], dp_locked}; s_w44 <= {s_w44[0], dp_w44}; s_w48 <= {s_w48[0], dp_w48};
        s_fs44 <= {s_fs44[0], br_fs44}; s_pg <= {s_pg[0], ana_pg};
        s_j0 <= {s_j0[0], dp_j[0]}; s_j1 <= {s_j1[0], dp_j[1]};
    end
    // buttons: sampled every 2^16 cclk (5.5 ms), a press is a high -> low step. INPUT: a short press (released
    // before 0.6 s) selects the next input, a long press (held 0.6 s) the next effect.
    reg [15:0] dt = 0;
    reg [2:0] b0 = 3'b111, b1 = 3'b111;
    always @(posedge cclk) begin
        dt <= dt + 1'b1;
        if (dt == 0) begin b0 <= {btn_input, btn_vup, btn_vdn}; b1 <= b0; end
    end
    wire [2:0] press = (dt == 16'd1) ? (b1 & ~b0) : 3'b000;
    wire stick = (dt == 16'd2);                // the 5.5 ms tick of the slow timers
    reg [6:0] hold = 0;
    reg held = 0;
    // effects (sim/fx.py): 0 bypass, 1 tone, 2 crossfeed, 3 reverb, 4 width; tone settings 0..8 (4 = flat)
    reg [2:0] eff = 3'd0, eff_q = 3'd0;
    reg [3:0] bass = 4'd4, treble = 4'd4;
    reg [7:0] flash = 0;                       // after an effect change: the rate LEDs show its number, ~1.4 s
    wire [7:0] u_d;
    wire u_v;
    uart_rx u_urx (.clk(cclk), .rx(uart_rx), .data(u_d), .valid(u_v));
    reg [7:0] u_cmd = 0;
    wire u_dig = u_v && u_d >= "0" && u_d <= "9";
    wire [3:0] u_n = u_d[3:0];
    wire want_fs44 = (sel == 2'd0) ? s_fs44[1] : (s_w44[1] ? 1'b1 : (s_w48[1] ? 1'b0 : fam44));
    wire fam_sw = (want_fs44 != fam44) && (sel == 2'd0 || mc[MUTE_BIT] || !s_lock[1]);
    wire j_sw = {s_j1[1], s_j0[1]} != j_seen;
    reg [1:0] sel_q = 0;
    wire sel_sw = sel != sel_q;
    wire eff_sw = eff != eff_q;
    always @(posedge cclk) begin
        if (fam_sw) fam44 <= want_fs44;
        if (dt == 16'd1) begin
            if (!b0[2]) begin                  // INPUT held
                if (hold != 7'h7f) hold <= hold + 1'b1;
                if (hold == 7'd109) begin eff <= (eff == 3'd4) ? 3'd0 : eff + 1'b1; held <= 1'b1; end
            end else begin
                if (hold != 0 && !held) sel <= (sel == 2'd2) ? 2'd0 : sel + 1'b1;
                hold <= 0; held <= 1'b0;
            end
        end
        if (press[1]) vol <= (vol < 8'd2) ? 8'd0 : vol - 8'd2;          // volume up: 1 dB
        if (press[0]) vol <= (vol > 8'd158) ? 8'd160 : vol + 8'd2;      // volume down: 1 dB
        // UART commands, a letter then a digit: e0..e4 effect, b0..b8 bass, t0..t8 treble, i0..i2 input
        if (u_v) begin
            if (u_dig && u_cmd == "e" && u_n <= 4'd4) eff <= u_n[2:0];
            if (u_dig && u_cmd == "b" && u_n <= 4'd8) bass <= u_n;
            if (u_dig && u_cmd == "t" && u_n <= 4'd8) treble <= u_n;
            if (u_dig && u_cmd == "i" && u_n <= 4'd2) sel <= u_n[1:0];
            u_cmd <= u_d;
        end
        eff_q <= eff;
        sel_q <= sel;
        if (eff_sw) flash <= 8'hff; else if (flash != 0 && stick) flash <= flash - 1'b1;
        j_seen <= {s_j1[1], s_j0[1]};
        if (fam_sw) rcc <= 0; else if (!rcc[RST_BIT] && (FAST || stick)) rcc <= rcc + 1'b1;
        if (fam_sw || j_sw || sel_sw || eff_sw || !s_lock[1] || !s_pg[1] || !rcc[RST_BIT]) mc <= 0;
        else if (!mc[MUTE_BIT] && (FAST || stick)) mc <= mc + 1'b1;
    end
    assign mute_n = mc[MUTE_BIT];
    assign osc44_en = fam44;
    assign osc48_en = ~fam44;
    wire dp_rst_c = ~rcc[RST_BIT];

    // ------------------------------------------------------------------ datapath domain (clk = MCLK)
    reg [1:0] rs = 2'b11;
    always @(posedge clk) rs <= {rs[0], dp_rst_c};
    wire rst = rs[1];
    reg [1:0] sel_a = 0, sel_d = 0;
    reg [7:0] vol_a = 0, vol_d = 0;
    always @(posedge clk) begin sel_a <= sel; sel_d <= sel_a; vol_a <= vol; vol_d <= vol_a; end
    always @(posedge clk) br_mclk <= ~br_mclk;

    // timebase: ph counts MCLK mod 8 and never stops. DIV_CLR_N is low during ph 7, so the external 74LVC163 clears
    // at every ph 7 -> 0 edge and its count equals ph (Q1 = MCLK/4 rises at ph 1 -> 2 and 5 -> 6).
    // clk_s = MCLK/4 (12.288 MHz, ph[1] on a global buffer) runs the CIC and the modulator: left and right alternate on
    // its cycles, one update each per 8 MCLK as before. nextpnr times that domain at 12.288 MHz (PCF set_frequency),
    // which its 48-bit adders need; every MCLK <-> clk_s crossing is a register that changes >= 1 MCLK away from the
    // other clock's edges (clk_s rises at ph 1 -> 2 and 5 -> 6).
    reg [2:0] ph = 0;
    always @(posedge clk) begin ph <= ph + 1'b1; div_clr_n <= (ph != 3'd6); end
    reg dsm_tick = 0;                          // ph == 7 && !rst, decoded a cycle ahead (a flip-flop: timing)
    always @(posedge clk) dsm_tick <= (ph == 3'd6) && !rst;
    wire clk_s;
`ifdef SYNTHESIS
    SB_GB u_gbs (.USER_SIGNAL_TO_GLOBAL_BUFFER(ph[1]), .GLOBAL_BUFFER_OUTPUT(clk_s));
`else
    assign clk_s = ph[1];
`endif

    // sources
    wire [23:0] i2s_l, i2s_r;
    wire i2s_tog;
    i2s_rx u_i2s (.bclk(i2s_bclk), .lrck(i2s_lrck), .data(i2s_data), .l(i2s_l), .r(i2s_r), .tog(i2s_tog));
    reg [2:0] tg = 0;
    always @(posedge clk) tg <= {tg[1:0], i2s_tog};
    wire i2s_stb = tg[2] ^ tg[1];
    wire [23:0] sp_l, sp_r;
    wire sp_stb;
    spdif_rx u_sp (.clk(clk), .rst(rst), .din(sel_d == 2'd1 ? spdif_coax : spdif_opt), .l(sp_l), .r(sp_r),
                   .stb(sp_stb));
    // the source select registered (one MCLK of latency): the receivers' decode logic ends at these registers, not
    // at the sample latch
    reg src_stb = 0;
    reg [23:0] src_l = 0, src_r = 0, i2s_lc = 0, i2s_rc = 0;   // BCLK -> MCLK: plain capture before the mux
    always @(posedge clk) begin
        i2s_lc <= i2s_l;
        i2s_rc <= i2s_r;
        src_stb <= (sel_d == 2'd0) ? i2s_stb : sp_stb;
        src_l <= (sel_d == 2'd0) ? i2s_lc : sp_l;
        src_r <= (sel_d == 2'd0) ? i2s_rc : sp_r;
    end

    // frame period -> rate multiple j (fs = 48k * 2^j or 44.1k * 2^j) and, for S/PDIF, the oscillator family
    reg [11:0] pc = 0, per = 12'd1024;
    reg [23:0] lat_l = 0, lat_r = 0;
    always @(posedge clk) begin
        if (src_stb) begin per <= pc; pc <= 0; lat_l <= src_l; lat_r <= src_r; end
        else if (pc != 12'hfff) pc <= pc + 1'b1;
    end
    // MCLK -> cclk status, registered here so the control domain samples plain registers
    reg dp_locked_r = 0, dp_w44_r = 0, dp_w48_r = 0, fam44_c = 0;
    assign dp_locked = dp_locked_r;
    wire [1:0] j_c = (per >= 12'd768) ? 2'd0 : (per >= 12'd384) ? 2'd1 : (per >= 12'd192) ? 2'd2 : 2'd3;
    reg [1:0] j = 0;                               // registered: the rate compares stay out of the datapath's paths
    reg [2:0] lr = 3'd6;                           // CIC ratio R = 2^lr (64 .. 8)
    always @(posedge clk) begin j <= j_c; lr <= 3'd6 - {1'b0, j}; end
    wire [13:0] pn = {2'b00, per} << j;
    assign dp_j = j;
    always @(posedge clk) begin
        fam44_c <= fam44;
        dp_locked_r <= (pc != 12'hfff);
        dp_w44_r <= !fam44_c && (pn > 14'd1070);   // source slower than this clock's family: 44.1 kHz
        dp_w48_r <= fam44_c && (pn < 14'd980);     // faster: 48 kHz
    end
    assign dp_w44 = dp_w44_r;
    assign dp_w48 = dp_w48_r;

    // volume (and silence without a source or when the bridge mutes)
    // one 24 x 16 multiplier shared by both channels (left on even cycles, right on odd): the samples change once
    // per input period (>= 128 MCLK), so each channel's product is fresh two cycles after any change
    // Q0.15 gain, 32767 = 0 dB: the table in block RAM (registered read), not a LUT tree in front of the multiplier
    reg signed [15:0] vrom [0:255];
    integer vi;
    initial begin
        for (vi = 0; vi < 256; vi = vi + 1) vrom[vi] = 0;
`include "vol_init.vh"
    end
    reg signed [15:0] g = 0;
    always @(posedge clk) g <= vrom[vol_d];
    wire play = dp_locked && !(sel_d == 2'd0 && !br_mute);
    reg signed [23:0] xv_l = 0, xv_r = 0;
    reg lr_ph = 0;
    wire signed [39:0] pv = $signed(lr_ph ? lat_r : lat_l) * g;
    always @(posedge clk) begin
        lr_ph <= ~lr_ph;
        if (lr_ph) xv_r <= play ? pv[38:15] : 24'sd0;
        else       xv_l <= play ? pv[38:15] : 24'sd0;
    end

    // rate tree: low-rate tick every R modulator ticks (2 fs), input tick every other one
    reg [5:0] rc = 0;
    reg half = 0;
    wire [5:0] rmax = (6'd1 << lr) - 1'b1;
    // the tick strobes come straight from flip-flops, decoded a cycle ahead (ph 6: rc, half and rmax only change at
    // a ph 7 tick, so their values at ph 6 are the ones the tick sees): no decode chain in front of the halfband / fx
    // start logic (nextpnr's MCLK critical path went ph -> dsm_tick -> lo_tick -> in_tick -> hb_go -> wst)
    reg lo_tick = 0, in_tick = 0;
    always @(posedge clk) begin
        lo_tick <= (ph == 3'd6) && !rst && (rc >= rmax);
        in_tick <= (ph == 3'd6) && !rst && (rc >= rmax) && !half;
    end
    always @(posedge clk)
        if (rst) begin rc <= 0; half <= 0; end
        else begin
            if (dsm_tick) rc <= (rc >= rmax) ? 6'd0 : rc + 1'b1;
            if (lo_tick) half <= ~half;            // lo_tick implies dsm_tick
        end

    wire signed [23:0] hb0_l, hb1_l, hb0_r, hb1_r;
    // effects at fs, before the interpolator, up to 96 kHz (j <= 1). Effect 0, or above 96 kHz: the halfband
    // starts at in_tick on the volume output, exactly as without the engine. Otherwise the engine runs at in_tick
    // and the halfband starts on its done pulse (the outputs are consumed at the next in_tick either way).
    reg [2:0] eff_a = 0, eff_d = 0;
    reg [3:0] bass_a = 4, bass_d = 4, treb_a = 4, treb_d = 4;
    always @(posedge clk) begin
        eff_a <= eff; eff_d <= eff_a; bass_a <= bass; bass_d <= bass_a; treb_a <= treble; treb_d <= treb_a;
    end
    reg fx_on = 0;                                 // registered: eff_d / j change only with a mute and a clear
    always @(posedge clk) fx_on <= (eff_d != 3'd0) && !j[1];
    wire signed [23:0] fy_l, fy_r;
    wire fx_done, fx_ran;
    fx u_fx (.clk(clk), .rst(rst), .start(in_tick && fx_on), .jsel(j[0]), .eff(eff_d), .bass(bass_d),
             .treble(treb_d), .xl(xv_l), .xr(xv_r), .yl(fy_l), .yr(fy_r), .done(fx_done), .ran(fx_ran));
    // the halfband's start and inputs registered (timing): it starts one MCLK later, well inside the input period
    reg hb_go = 0;
    reg signed [23:0] hb_xl = 0, hb_xr = 0;
    always @(posedge clk) begin
        hb_go <= (in_tick && !fx_on) || fx_done;
        hb_xl <= fx_done ? fy_l : xv_l;
        hb_xr <= fx_done ? fy_r : xv_r;
    end
    hb2x_st u_hb (.clk(clk), .rst(rst), .start(hb_go), .xl(hb_xl), .xr(hb_xr),
                  .y0l(hb0_l), .y1l(hb1_l), .y0r(hb0_r), .y1r(hb1_r));
    reg signed [23:0] p1_l = 0, p1_r = 0, ci_l = 0, ci_r = 0;
    always @(posedge clk) if (lo_tick) begin
        if (!half) begin ci_l <= hb0_l; ci_r <= hb0_r; p1_l <= hb1_l; p1_r <= hb1_r; end
        else begin ci_l <= p1_l; ci_r <= p1_r; end
    end
    // a new low-rate sample: lo_tog flips at lo_tick (ph 7 -> 0); the clk_s side sees it at its next edge
    reg lo_tog = 0;
    always @(posedge clk) if (lo_tick) lo_tog <= ~lo_tog;

    // ------------------------------------------------------------------ CIC + modulator (clk_s = MCLK/4)
    reg [1:0] rs_s = 2'b11;
    always @(posedge clk_s) rs_s <= {rs_s[0], rst};
    wire rst_s = rs_s[1];
    reg cs = 0;                                    // 0: the left channel's update, 1: the right one's
    // Every MCLK -> clk_s crossing is a plain register hop (nextpnr times it against one MCLK period, not knowing
    // clk_s = MCLK/4): lo_tog and the low-rate samples are captured together at a clk_s edge (they changed >= 1 MCLK
    // before it); the event is detected one clk_s cycle later, when the captured samples have settled.
    reg lo_s = 0, lo_q = 0, pend_l = 0, pend_r = 0;
    reg signed [23:0] ci_ls = 0, ci_rs = 0;
    wire lo_ev = lo_s != lo_q;
    always @(posedge clk_s) begin
        lo_s <= lo_tog;
        ci_ls <= ci_l;
        ci_rs <= ci_r;
        lo_q <= lo_s;
        if (rst_s) begin cs <= 0; pend_l <= 0; pend_r <= 0; end
        else begin
            cs <= ~cs;
            if (!cs) pend_l <= 1'b0; else pend_r <= 1'b0;     // taken by this update
            if (lo_ev) begin pend_l <= 1'b1; pend_r <= 1'b1; end   // ... unless a new one arrived
        end
    end
    wire l_slot = !cs && !rst_s;                   // the testbench's tap: the left update happens at this edge
    wire signed [23:0] u_l, u_r;
    reg [2:0] lr_s = 3'd6;                         // the CIC ratio in the clk_s domain (changes only with the rate)
    always @(posedge clk_s) lr_s <= lr;
    cic3 u_cicl (.clk(clk_s), .rst(rst_s), .slot(!cs), .pend(pend_l), .x(ci_ls), .lr(lr_s), .y(u_l));
    cic3 u_cicr (.clk(clk_s), .rst(rst_s), .slot(cs), .pend(pend_r), .x(ci_rs), .lr(lr_s), .y(u_r));
    wire yb_l;                                     // the left output bit at its update: the testbench's tap
    wire yl, yr;
    dsm5_st u_dsm (.clk(clk_s), .rst(rst_s), .cs(cs), .u_l(u_l), .u_r(u_r), .yl(yl), .yr(yr), .yb_a(yb_l));
    // Return-to-zero at the pins: the 74LVC163's Q1 (MCLK/4) clocks the flops twice per modulator period, at the
    // ph 1 -> 2 and 5 -> 6 edges. The pins carry the bit from the ph 7 -> 0 edge (sampled at 1 -> 2) and zero on
    // both legs from 3 -> 4 (sampled at 5 -> 6): 2 MCLK of setup and of hold. yl / yr change at clk_s edges (ph 1 -> 2,
    // 5 -> 6), >= 2 MCLK before ph 7 -> 0.
    reg yl_c = 0, yr_c = 0;                        // clk_s -> MCLK: one plain register, then the RTZ coder
    always @(posedge clk) begin
        yl_c <= yl;
        yr_c <= yr;
        if (ph == 3'd7) begin ds_lp <= yl_c; ds_ln <= ~yl_c; ds_rp <= yr_c; ds_rn <= ~yr_c; end
        else if (ph == 3'd3) begin ds_lp <= 1'b0; ds_ln <= 1'b0; ds_rp <= 1'b0; ds_rn <= 1'b0; end
    end

    // indicators: the input LEDs hang on pins 39-41, the UP5K's dedicated RGB current sinks (SB_RGBA_DRV; they are
    // not general I/O), rate LEDs active high
`ifdef SYNTHESIS
    SB_RGBA_DRV #(.CURRENT_MODE("0b1"), .RGB0_CURRENT("0b000011"), .RGB1_CURRENT("0b000011"),
                  .RGB2_CURRENT("0b000011"))
        rgb (.CURREN(1'b1), .RGBLEDEN(1'b1), .RGB0PWM(sel == 2'd0), .RGB1PWM(sel == 2'd1), .RGB2PWM(sel == 2'd2),
             .RGB0(led_usb_k), .RGB1(led_coax_k), .RGB2(led_opt_k));
`else
    assign led_usb_k = ~(sel == 2'd0);
    assign led_coax_k = ~(sel == 2'd1);
    assign led_opt_k = ~(sel == 2'd2);
`endif
    // rate LEDs; for ~1.4 s after an effect change they blink its number instead (x1 / x2 / x4 = its bits,
    // 44k and 48k blink together to mark the display)
    wire fl = flash != 0;
    wire blink = flash[5];
    assign led_44k = fl ? blink : fam44 & s_lock[1];
    assign led_48k = fl ? blink : ~fam44 & s_lock[1];
    assign led_x1 = fl ? blink & eff[0] : s_lock[1] && {s_j1[1], s_j0[1]} == 2'd0;
    assign led_x2 = fl ? blink & eff[1] : s_lock[1] && {s_j1[1], s_j0[1]} == 2'd1;
    assign led_x4 = fl ? blink & eff[2] : s_lock[1] && {s_j1[1], s_j0[1]} == 2'd2;
    assign led_x8 = fl ? 1'b0 : s_lock[1] && {s_j1[1], s_j0[1]} == 2'd3;
    assign uart_tx = 1'b1;
endmodule

// I2S receiver in the BCLK domain (BCLK is a divided MCLK: the bridge runs from our clock). 32-bit slots, the
// top 24 bits kept. tog flips once per frame, after the right word.
module i2s_rx (input wire bclk, lrck, data, output reg [23:0] l, r, output reg tog);
    initial begin l = 0; r = 0; tog = 0; end
    reg [30:0] sr = 0;
    reg lr_d = 0;
    wire [31:0] word = {sr, data};
    always @(posedge bclk) begin
        sr <= word[30:0];
        lr_d <= lrck;
        if (lrck != lr_d) begin
            if (lrck) l <= word[31:8];
            else begin r <= word[31:8]; tog <= ~tog; end
        end
    end
endmodule

// S/PDIF receiver: transition intervals measured in MCLK cycles, classified as 1, 2 or 3 cells against the
// shortest interval seen (the cell), biphase-mark decoded, preambles B/M (left) and W (right). Up to 96 kHz at
// 49.152 MHz (4 MCLK per cell); 192 kHz needs DDR input sampling (rev B).
module spdif_rx (input wire clk, rst, din, output reg [23:0] l, r, output reg stb);
    initial begin l = 0; r = 0; stb = 0; end
    reg [2:0] sy = 0;
    always @(posedge clk) sy <= {sy[1:0], din};
    wire edg = sy[2] ^ sy[1];
    reg [7:0] t = 0, cellw = 8'd8, cmin = 8'hff;     // "cell" is a Verilog-2001 keyword
    reg [11:0] wcnt = 0;
    // three stages per transition (intervals are >= 4 MCLK apart up to 96 kHz): ev1 the interval t_e that just
    // ended, ev2 its class u (1, 2 or 3 cells) from registered thresholds, then the decode
    reg [9:0] c3 = 10'd24, c5 = 10'd40;              // 3 and 5 x the cell, registered (the cell changes rarely)
    reg [7:0] t_e = 0, te2 = 0;
    reg ev1 = 0, ev2 = 0;
    reg [1:0] u = 2'd1;
    wire [9:0] t2 = {1'b0, t_e, 1'b0};
    always @(posedge clk) begin
        c3 <= {2'b00, cellw} + {1'b0, cellw, 1'b0};
        c5 <= {2'b00, cellw} + {cellw, 2'b00};
        ev1 <= edg && !rst;
        if (edg) t_e <= t;
        ev2 <= ev1;
        te2 <= t_e;
        if (ev1) u <= (t2 < c3) ? 2'd1 : (t2 < c5) ? 2'd2 : 2'd3;
    end
    reg pre = 0, pend = 0, right = 0;
    reg [3:0] pcells = 0;
    reg [1:0] pidx = 0;
    reg [5:0] slot = 0;
    reg [23:0] sh = 0;
    // a fourth stage (timing): the class's derived flags registered at ev2 (pre / pend / pcells only change at the
    // previous event's ev3, >= 4 MCLK earlier), the decode at ev3
    reg ev3 = 0, dv = 0, dbit = 0, u3 = 0, u2 = 0, pc_ge8 = 0;
    reg [3:0] pc_n = 0;
    reg [7:0] te3 = 0;
    always @(posedge clk) begin
        ev3 <= ev2;
        te3 <= te2;
        dv <= !pre && u != 2'd3 && (u == 2'd2 || pend);
        dbit <= (u == 2'd1);
        u3 <= (u == 2'd3);
        u2 <= (u == 2'd2);
        pc_n <= pcells + u;
        pc_ge8 <= ({1'b0, pcells} + {3'd0, u}) >= 5'd8;
    end
    always @(posedge clk) begin
        stb <= 1'b0;
        if (rst) begin pre <= 0; pend <= 0; slot <= 0; t <= 0; end
        else begin
            if (edg) t <= 8'd1; else if (t != 8'hff) t <= t + 1'b1;
            if (ev3) begin
            wcnt <= wcnt + 1'b1;
            if (wcnt == 0) begin cellw <= (cmin < 8'd2) ? 8'd2 : cmin; cmin <= 8'hff; end
            else if (te3 < cmin) cmin <= te3;
            if (pre) begin
                if (pidx == 2'd1) right <= u2;
                pidx <= pidx + 1'b1;
                pcells <= pc_n;
                if (pc_ge8) begin pre <= 0; slot <= 6'd4; pend <= 0; end
            end else if (u3) begin
                pre <= 1; pcells <= 4'd3; pidx <= 2'd1;
            end else if (!dv) pend <= 1'b1;
            else begin
                pend <= 0;
                slot <= slot + 1'b1;
                if (slot >= 6'd4 && slot < 6'd28) sh <= {dbit, sh[23:1]};
                if (slot == 6'd27) begin
                    if (right) begin r <= {dbit, sh[23:1]}; stb <= 1'b1; end
                    else l <= {dbit, sh[23:1]};
                end
            end
            end
        end
    end
endmodule

// Halfband 2x interpolator for both channels, polyphase: y0 = sum_k hb_coef(k) x[m-k] (66 taps), y1 = x[m-32].
// The taps are symmetric (c[k] = c[65-k]), so each multiply takes the pre-added pair x[m-j] + x[m-65+j], j = 0..32:
// the same integer sum as 66 multiplies. Two copies of the history (block RAM, both written, one read port each)
// give both samples of a pair in one cycle; one MAC serves L then R: ~71 MCLK per input sample (128 available at
// 384 kHz).
module hb2x_st (input wire clk, rst, start, input wire signed [23:0] xl, xr,
                output reg signed [23:0] y0l, y1l, y0r, y1r);
    initial begin y0l = 0; y1l = 0; y0r = 0; y1r = 0; end
`include "coefs.vh"
    reg signed [23:0] ma [0:255];
    reg signed [23:0] mb [0:255];
    integer i;
    initial for (i = 0; i < 256; i = i + 1) begin ma[i] = 0; mb[i] = 0; end
    reg [6:0] wp = 0;
    reg [7:0] waddr = 0, ra = 0, rb = 0;
    reg we = 0;
    reg signed [23:0] wd = 0, xr_h = 0, qa = 0, qb = 0;
    always @(posedge clk) begin
        if (we) begin ma[waddr] <= wd; mb[waddr] <= wd; end
        qa <= ma[ra];
        qb <= mb[rb];
    end
    reg [1:0] wst = 0;                 // 1: write L done, writing R next; 2: MAC loop running
    reg [5:0] j = 0;
    reg ch = 0;
    reg v0 = 0, v1 = 0, v2 = 0, v3 = 0;
    reg [5:0] ja = 0, jb = 0, jc = 0, jd = 0;
    reg cha = 0, chb = 0, chc = 0, chd = 0;
    // one more stage after the block-RAM read (timing): qa2 / qb2 register the read data, v1x / jbx / chbx follow it
    reg v1x = 0, chbx = 0;
    reg [5:0] jbx = 0;
    reg signed [23:0] qa2 = 0, qb2 = 0;
    (* keep *) reg signed [24:0] pair = 0;      // a fabric register: kept out of the MAC16's input register (timing)
    reg signed [40:0] prod = 0;
    // the 41-bit accumulate in two halves (timing at 49 MHz): the low 21 bits at v3, the high 20 bits plus the low
    // half's registered carry at v4. {acc_hi, acc_lo_d} is the same integer the single 41-bit add gave.
    reg [20:0] acc_lo = 0, acc_lo_d = 0;
    reg [19:0] acc_hi = 0, prod_hi = 0;
    reg c_lo = 0, first4 = 0, v4 = 0;
    reg [5:0] je = 0;
    reg che = 0;
    wire signed [40:0] acc = {acc_hi, acc_lo_d};
    reg signed [23:0] y1n = 0, y1h = 0;
    reg fin = 0, fin_ch = 0;
    reg jd0 = 0;                       // jd == 0, registered with jd (no compare in front of the adder)
    wire [21:0] lo_n = (jd0 ? 22'd0 : {1'b0, acc_lo}) + {1'b0, prod[20:0]};
    // acc >>> 15 saturated to 24 bits: out of range exactly when acc[40:38] are not all equal
    wire signed [23:0] y0s = (&acc[40:38] || ~|acc[40:38]) ? acc[38:15] : (acc[40] ? -24'sh800000 : 24'sh7fffff);
    // the coefficients in block RAM: read at stage v1 (jb), used at v2 (jc)
    reg signed [15:0] crom [0:63];
    reg signed [15:0] cq = 0;
    integer ci;
    initial begin
        for (ci = 0; ci < 64; ci = ci + 1) crom[ci] = 0;
`include "hb_init.vh"
    end
    always @(posedge clk) cq <= crom[jbx];
    always @(posedge clk) begin
        we <= 1'b0;
        v0 <= (wst == 2'd2); ja <= j; cha <= ch;
        v1 <= v0; jb <= ja; chb <= cha;
        v1x <= v1; jbx <= jb; chbx <= chb; qa2 <= qa; qb2 <= qb;
        v2 <= v1x; jc <= jbx; chc <= chbx;
        v3 <= v2; jd <= jc; chd <= chc; jd0 <= (jc == 6'd0);
        if (rst) begin wst <= 0; v0 <= 0; v1 <= 0; v1x <= 0; v2 <= 0; v3 <= 0; v4 <= 0; wp <= 0; end
        else begin
            if (start) begin
                waddr <= {1'b0, wp}; wd <= xl; we <= 1'b1; xr_h <= xr; wst <= 2'd1;
            end else if (wst == 2'd1) begin
                waddr <= {1'b1, wp}; wd <= xr_h; we <= 1'b1; wst <= 2'd2; j <= 0; ch <= 0;
            end else if (wst == 2'd2) begin
                ra <= {ch, wp - {1'b0, j}};
                rb <= {ch, wp - 7'd65 + {1'b0, j}};
                if (j == 6'd32) begin
                    j <= 0;
                    if (ch) wst <= 2'd0;
                    ch <= ~ch;
                end else j <= j + 1'b1;
            end
            if (v1x) begin                                  // qa2 / qb2 hold the pair issued three cycles ago
                pair <= qa2 + qb2;
                if (jbx == 6'd32) y1n <= qa2;               // x[m-32]
            end
            if (v2) prod <= pair * cq;                      // cq = crom[jc], read a cycle earlier
            v4 <= v3; je <= jd; che <= chd; first4 <= jd0;
            if (v3) begin acc_lo <= lo_n[20:0]; c_lo <= lo_n[21]; prod_hi <= prod[40:21]; end
            if (v4) begin
                acc_hi <= (first4 ? 20'd0 : acc_hi) + prod_hi + {19'd0, c_lo};
                acc_lo_d <= acc_lo;
            end
            // the channel's last tap: saturate the finished sum one cycle later (no compare chained on the add)
            fin <= v4 && (je == 6'd32);
            fin_ch <= che;
            y1h <= y1n;
            if (fin) begin
                if (fin_ch) begin
                    y0r <= y0s;
                    y1r <= y1h;
                    wp <= wp + 1'b1;
                end else begin
                    y0l <= y0s;
                    y1l <= y1h;
                end
            end
        end
    end
endmodule

// Effects engine (sim/fx.py documents the instruction set and holds the bit-exact model): one program per input
// sample, 2-4 MCLK per instruction, ~300 MCLK for the reverb (512 available at 96 kHz; the top bypasses the
// engine above 96 kHz). Program ROM, coefficient table and register file in block RAM, delay lines in two SPRAMs,
// one 24 x 16 multiply (2 SB_MAC16) into a 42-bit accumulator. When the effect or the rate changes, a sweep clears
// the delay memory and registers (0.7 ms, output silent) so the model's all-zero start is the hardware's too.
module fx (input wire clk, rst, start, input wire jsel, input wire [2:0] eff, input wire [3:0] bass, treble,
           input wire signed [23:0] xl, xr,
           output wire signed [23:0] yl, yr, output reg done, output reg ran);
`include "fx.vh"
    initial begin done = 0; ran = 0; end
    // the outputs: the program's OUT words, or zero after a clear (a flag, so the clear branches do not sit in the
    // output registers' enable logic)
    reg signed [23:0] yl_i = 0, yr_i = 0;
    reg zo = 1;
    assign yl = zo ? 24'sd0 : yl_i;
    assign yr = zo ? 24'sd0 : yr_i;
    reg [23:0] rom [0:511];
    reg signed [15:0] ctab [0:255];
    reg signed [23:0] rf [0:63];
    integer i;
    initial begin
        for (i = 0; i < 64; i = i + 1) rf[i] = 0;
`include "fx_init.vh"
    end
    localparam IDLE = 4'd0, LD1 = 4'd1, FETCH = 4'd2, DEC = 4'd3, EX = 4'd4, ACC = 4'd5, RD1 = 4'd6, RD2 = 4'd7,
               WR1 = 4'd8, SWEEP = 4'd9, WR0 = 4'd10, WRB = 4'd11, ACC2 = 4'd12, WRC = 4'd13, OUTW = 4'd14, RDA = 4'd15;
    localparam OP_END = 4'd0, OP_CLR = 4'd1, OP_MACR = 4'd2, OP_MACM = 4'd3, OP_STR = 4'd4, OP_RDM = 4'd5,
               OP_WRM = 4'd6, OP_OUT = 4'd7;
    (* fsm_encoding = "one-hot" *) reg [3:0] st = SWEEP;
    reg swc_last = 0;                  // swc == 32767 this cycle, compared a cycle ahead (timing)
    reg [8:0] pc = 0;
    reg [23:0] ir = 0;
    reg signed [41:0] acc = 0, wacc = 0;               // 42 bits: a few 2^38 products cannot reach 2^41
    reg signed [39:0] prod = 0;
    reg acc_c = 0, out_r = 0, macm = 0;
    reg [8:0] pstart = 0;              // the program's first word, registered (eff / jsel change only with a clear)
    always @(posedge clk) pstart <= fx_pstart(eff, jsel);
    reg [2:0] rd_bank = 0;
    reg [11:0] rd_fa = 0;
    reg signed [23:0] wtz = 0, wsh = 0;
    reg winc = 0;
    reg signed [23:0] mreg = 0, rq = 0, xr_h = 0;
    reg signed [15:0] cq = 0;
    reg [11:0] n = 0;
    reg [15:0] swc = 0;
    reg [2:0] e_ok = 0;
    reg j_ok = 0, j_r = 0;
    reg [3:0] bass_r = 4, treble_r = 4;
    reg [1:0] msh = 0;
    reg rf_we = 0;
    reg [5:0] rf_wa = 0;
    reg signed [23:0] rf_wd = 0;
    reg [14:0] m_a = 0;
    reg [15:0] m_d = 0;
    reg m_we = 0;
    wire [15:0] m_q;
    spram32k u_mem (.clk(clk), .addr(m_a), .din(m_d), .we(m_we), .dout(m_q));
    wire [3:0] op = ir[23:20];
    wire [11:0] fa = ir[19:8];
    wire [7:0] fb = ir[7:0];
    // coefficient address (fx.coef_addr): static bank per rate, bass / treble banks per rate and setting
    wire [4:0] bi = (j_r ? 5'd9 : 5'd0) + {1'b0, bass_r};
    wire [4:0] ti = (j_r ? 5'd9 : 5'd0) + {1'b0, treble_r};
    wire [7:0] caddr = (fb[7:6] == 2'd0) ? {2'b00, j_r, fb[4:0]} :
                       (fb[7:6] == 2'd1) ? 8'd64 + {1'b0, bi, 2'b00} + {6'd0, fb[1:0]} :
                                           8'd136 + {1'b0, ti, 2'b00} + {6'd0, fb[1:0]};
    always @(posedge clk) begin
        ir <= rom[pc];
        cq <= ctab[caddr];
        if (rf_we) rf[rf_wa] <= rf_wd;
        rq <= rf[fa[5:0]];
    end
    // saturations as "are the top bits all equal" tests (the same result as the compares, no carry chains)
    function signed [23:0] sat24(input signed [41:0] a);       // a >>> 13 into 24 bits
        sat24 = (&a[41:36] || ~|a[41:36]) ? a[36:13] : (a[41] ? -24'sh800000 : 24'sh7fffff);
    endfunction
    // delay-line words: ACC / 2^(13 + (8, 5, 7, 6)) truncated toward zero, so every value in a feedback loop of gain
    // < 1 shrinks to 0 (floor sticks at -1 LSB, round-to-nearest at +-1). Stage 1 (bias): negative values get
    // 2^k - 1 added; stage 2: the shift and the saturation.
    function signed [41:0] tz_bias(input signed [41:0] a, input [1:0] code);
        begin
            if (!a[41]) tz_bias = a;
            else case (code)
                2'd0: tz_bias = a + 42'sd2097151;
                2'd1: tz_bias = a + 42'sd262143;
                2'd2: tz_bias = a + 42'sd1048575;
                default: tz_bias = a + 42'sd524287;
            endcase
        end
    endfunction
    // tz_bias then >>> s in one 24-bit increment: floor((a + 2^s - 1) / 2^s) = (a >>> s) + (a < 0 && a mod 2^s != 0),
    // the same integer, without a 42-bit carry chain (s = 21, 18, 20, 19 for code 0..3)
    function signed [23:0] tz_sh(input signed [41:0] a, input [1:0] code);
        case (code)
            2'd0: tz_sh = {{3{a[41]}}, a[41:21]};
            2'd1: tz_sh = a[41:18];
            2'd2: tz_sh = {{2{a[41]}}, a[41:20]};
            default: tz_sh = {a[41], a[41:19]};
        endcase
    endfunction
    function tz_inc(input signed [41:0] a, input [1:0] code);
        case (code)
            2'd0: tz_inc = a[41] && |a[20:0];
            2'd1: tz_inc = a[41] && |a[17:0];
            2'd2: tz_inc = a[41] && |a[19:0];
            default: tz_inc = a[41] && |a[18:0];
        endcase
    endfunction
    function signed [15:0] sat16t(input signed [23:0] v);    // saturate the shifted word into 16 bits
        sat16t = (&v[23:15] || ~|v[23:15]) ? v[15:0] : (v[23] ? -16'sh8000 : 16'sh7fff);
    endfunction
    function signed [15:0] sat16(input signed [41:0] a, input [1:0] code);   // a >>> (21, 18, 20, 19) into 16 bits
        reg ok;
        reg [15:0] v;
        begin
            case (code)
                2'd0: begin ok = &a[41:36] || ~|a[41:36]; v = a[36:21]; end
                2'd1: begin ok = &a[41:33] || ~|a[41:33]; v = a[33:18]; end
                2'd2: begin ok = &a[41:35] || ~|a[41:35]; v = a[35:20]; end
                default: begin ok = &a[41:34] || ~|a[41:34]; v = a[34:19]; end
            endcase
            sat16 = ok ? v : (a[41] ? -16'sh8000 : 16'sh7fff);
        end
    endfunction
    function signed [23:0] unpack(input [15:0] w, input [1:0] code);           // << (8, 5, 7, 6)
        reg signed [23:0] e;
        begin
            e = {{8{w[15]}}, w};
            case (code)
                2'd0: unpack = e <<< 8;
                2'd1: unpack = e <<< 5;
                2'd2: unpack = e <<< 7;
                default: unpack = e <<< 6;
            endcase
        end
    endfunction
    // the start pulse registered: the engine reacts one MCLK later (the halfband waits for done either way), and the
    // rate tree's logic does not run into the engine's state decode
    reg start_q = 0;
    always @(posedge clk) start_q <= start;
    // registered (timing): 0 while a sweep runs, so the first IDLE cycle after one never sees the stale e_ok / j_ok
    reg need_clear = 0;
    always @(posedge clk) need_clear <= (st != SWEEP) && (eff != 3'd0) && (eff != e_ok || jsel != j_ok);
    // the register file's write address and data: a plain mux on the state every cycle (only rf_we is conditional),
    // so the state decode does not drive 30 clock enables (timing)
    always @(posedge clk) begin
        case (st)
            SWEEP: begin rf_wa <= swc[5:0]; rf_wd <= 24'sd0; end
            IDLE: begin rf_wa <= 6'd0; rf_wd <= xl; end
            LD1: begin rf_wa <= 6'd1; rf_wd <= xr_h; end
            default: begin rf_wa <= fa[5:0]; rf_wd <= sat24(acc); end
        endcase
    end
    always @(posedge clk) begin
        done <= 1'b0;
        rf_we <= 1'b0;
        m_we <= 1'b0;
        if (rst) begin
            st <= SWEEP; swc <= 0; swc_last <= 1'b0; e_ok <= 0;
        end else case (st)
            SWEEP: begin                         // zero the delay memory and the registers
                m_a <= swc[14:0]; m_d <= 16'd0; m_we <= 1'b1;
                rf_we <= 1'b1;
                swc <= swc + 1'b1;
                swc_last <= (swc == 16'd32766);
                if (swc_last) begin st <= IDLE; n <= 0; e_ok <= eff; j_ok <= jsel; end
                if (start_q) begin zo <= 1'b1; done <= 1'b1; ran <= 1'b0; end
            end
            IDLE: if (need_clear) begin
                st <= SWEEP; swc <= 0; swc_last <= 1'b0;
                if (start_q) begin zo <= 1'b1; done <= 1'b1; ran <= 1'b0; end
            end else if (start_q) begin
                rf_we <= 1'b1; xr_h <= xr;
                zo <= 1'b0;
                j_r <= jsel; bass_r <= bass; treble_r <= treble;
                pc <= pstart;
                acc <= 0;
                st <= LD1;
            end
            LD1: begin rf_we <= 1'b1; st <= FETCH; end
            FETCH: st <= DEC;                    // ir <= rom[pc]
            // pc steps once, here, for every instruction (one enable, not seven); what later states need from ir
            // is latched now (fa / fb reads happen in this cycle, macm for EX)
            DEC: begin pc <= pc + 1'b1; macm <= (op == OP_MACM); case (op)
                OP_END: begin done <= 1'b1; ran <= 1'b1; n <= n + 1'b1; st <= IDLE; end
                OP_CLR: begin acc <= 0; st <= FETCH; end
                OP_MACR, OP_MACM: st <= EX;      // rq / cq load this cycle
                OP_STR: begin rf_we <= 1'b1; st <= FETCH; end
                OP_RDM: begin rd_bank <= fb[6:4]; rd_fa <= fa; msh <= fb[1:0]; st <= RDA; end
                OP_WRM: begin
                    m_a <= {fb[6:4], n}; wacc <= acc; msh <= fb[1:0]; st <= WRB;
                end
                OP_OUT: begin out_r <= fb[0]; st <= OUTW; end
                default: begin st <= FETCH; end
            endcase end
            EX: begin prod <= (macm ? mreg : rq) * cq; st <= ACC; end
            // the 42-bit accumulate in two cycles (timing at 49 MHz): low 21 bits and their carry, then the high 21
            ACC: begin {acc_c, acc[20:0]} <= {1'b0, acc[20:0]} + {1'b0, prod[20:0]}; st <= ACC2; end
            ACC2: begin acc[41:21] <= acc[41:21] + {{2{prod[39]}}, prod[39:21]} + {20'd0, acc_c};
                        st <= FETCH; end
            RDA: begin m_a <= {rd_bank, n - rd_fa}; st <= RD1; end   // the address subtract in its own cycle
            RD1: st <= RD2;                      // the SPRAM samples m_a
            RD2: begin mreg <= unpack(m_q, msh); st <= FETCH; end
            OUTW: begin                          // OUT's write in its own state (timing: no op decode on the enables)
                if (out_r) yr_i <= sat24(acc); else yl_i <= sat24(acc);
                st <= FETCH;
            end
            // (wacc + bias) >>> s over two cycles: the shift and the round-toward-zero bit, then the increment
            WRB: begin wsh <= tz_sh(wacc, msh); winc <= tz_inc(wacc, msh); st <= WRC; end
            WRC: begin wtz <= wsh + {23'd0, winc}; st <= WR0; end
            WR0: begin m_d <= sat16t(wtz); m_we <= 1'b1; st <= WR1; end
            WR1: begin st <= FETCH; end
            default: st <= IDLE;
        endcase
    end
endmodule

// 32768 x 16 delay memory: the UP5K's two SPRAM256KA (one read or write per cycle, data the cycle after).
module spram32k (input wire clk, input wire [14:0] addr, input wire [15:0] din, input wire we,
                 output wire [15:0] dout);
`ifdef SYNTHESIS
    wire [15:0] d0, d1;
    reg hi = 0;
    SB_SPRAM256KA m0 (.ADDRESS(addr[13:0]), .DATAIN(din), .MASKWREN(4'b1111), .WREN(we & ~addr[14]),
                      .CHIPSELECT(~addr[14]), .CLOCK(clk), .STANDBY(1'b0), .SLEEP(1'b0), .POWEROFF(1'b1),
                      .DATAOUT(d0));
    SB_SPRAM256KA m1 (.ADDRESS(addr[13:0]), .DATAIN(din), .MASKWREN(4'b1111), .WREN(we & addr[14]),
                      .CHIPSELECT(addr[14]), .CLOCK(clk), .STANDBY(1'b0), .SLEEP(1'b0), .POWEROFF(1'b1),
                      .DATAOUT(d1));
    always @(posedge clk) hi <= addr[14];
    assign dout = hi ? d1 : d0;
`else
    reg [15:0] mem [0:32767];
    reg [15:0] q = 0;
    integer i;
    initial for (i = 0; i < 32768; i = i + 1) mem[i] = 0;
    always @(posedge clk) begin
        if (we) mem[addr] <= din;
        q <= mem[addr];
    end
    assign dout = q;
`endif
endmodule

// UART receiver, 8N1, 115200 baud from the 12 MHz control clock (104 clocks per bit).
module uart_rx #(parameter DIV = 104) (input wire clk, rx, output reg [7:0] data, output reg valid);
    initial begin data = 0; valid = 0; end
    reg [2:0] s = 3'b111;
    reg [6:0] cnt = 0;
    reg [3:0] bitn = 0;
    reg busy = 0;
    always @(posedge clk) begin
        s <= {s[1:0], rx};
        valid <= 1'b0;
        if (!busy) begin
            if (!s[2]) begin busy <= 1'b1; cnt <= DIV / 2; bitn <= 0; end
        end else if (cnt != 0) cnt <= cnt - 1'b1;
        else begin
            cnt <= DIV - 1;
            if (bitn == 0) begin if (s[2]) busy <= 1'b0; bitn <= 1; end          // false start: back to idle
            else if (bitn <= 8) begin data <= {s[2], data[7:1]}; bitn <= bitn + 1'b1; end
            else begin busy <= 1'b0; valid <= s[2]; end                             // stop bit
        end
    end
endmodule

// CIC interpolator, 3 stages, ratio R = 2^lr: combs at the low rate (lo), zero-stuffed integrators at the
// modulator rate (tick), gain R^2 removed by the shift. 40-bit registers: a CIC in two's-complement wrap-around is
// exact as long as its output fits (24 bits + R^2 <= 2^12 gain + sign = 37 bits), so this is bit-identical to any
// wider version.
// In the clk_s domain (81 ns per cycle): each update (slot) of this channel runs the integrators once, and when a new
// low-rate sample is pending the three combs too, their output entering the first integrator in the same update
// (the first update after the sample, as when the combs ran at the sample and the integrators at the next tick).
module cic3 (input wire clk, rst, slot, pend, input wire signed [23:0] x, input wire [2:0] lr,
             output reg signed [23:0] y);
    initial y = 0;
    reg signed [39:0] xd = 0, c1d = 0, c2d = 0, i1 = 0, i2 = 0, i3 = 0;
    wire signed [39:0] xe = x;
    wire signed [39:0] c1 = xe - xd, c2 = c1 - c1d, c3 = c2 - c2d;
    wire signed [39:0] sh = i3 >>> {lr, 1'b0};
    always @(posedge clk) begin
        if (rst) begin
            xd <= 0; c1d <= 0; c2d <= 0; i1 <= 0; i2 <= 0; i3 <= 0; y <= 0;
        end else if (slot) begin
            if (pend) begin xd <= xe; c1d <= c1; c2d <= c2; end
            i1 <= i1 + (pend ? c3 : 40'sd0);
            i2 <= i2 + i1;
            i3 <= i3 + i2;
            // saturate: out of the 24-bit range exactly when sh[39:23] are not all equal (no compare chains)
            y <= (&sh[39:23] || ~|sh[39:23]) ? sh[23:0] : (sh[39] ? -24'sh800000 : 24'sh7fffff);
        end
    end
endmodule

// 5th-order CIFB delta-sigma modulator, 1-bit: five delaying integrators with unit gains, feedback a_i,
// y = sign(s5). Bit-exact with sim/model.py dsm().
module dsm5_st (input wire clk, rst, cs, input wire signed [23:0] u_l, u_r,
                output reg yl, yr, output wire yb_a);
`include "coefs.vh"
    // One modulator datapath for both channels in the clk_s domain: every cycle is one channel's update (cs 0 left,
    // 1 right). Bank A holds the state of the channel updated now, bank B the other one; each update writes A's new
    // state into B and moves B into A. Each channel sees exactly the sequence of a per-channel modulator, so
    // model.dsm() stays bit-exact. The input scale for the next update's channel (u * KQ >>> KSHIFT, two adds) is
    // registered one cycle ahead; an update is then s_i + s_(i-1) + feedback (two adds) in an 81 ns cycle.
    reg signed [DSM_W1-1:0] s1a = 0, s1b = 0;
    reg signed [DSM_W2-1:0] s2a = 0, s2b = 0;
    reg signed [DSM_W3-1:0] s3a = 0, s3b = 0;
    reg signed [DSM_W4-1:0] s4a = 0, s4b = 0;
    reg signed [DSM_W5-1:0] s5a = 0, s5b = 0;
    reg signed [DSM_W1-1:0] ui = 0;                    // the scaled input of this cycle's channel
    wire signed [47:0] p_next = kq_mul(cs ? u_l : u_r);  // ... and of the next cycle's (its CIC output is settled)
    assign yb_a = ~s5a[DSM_W5-1];
    wire signed [DSM_W-1:0] f1 = yb_a ? -DSM_A1 : DSM_A1, f2 = yb_a ? -DSM_A2 : DSM_A2,
                            f3 = yb_a ? -DSM_A3 : DSM_A3, f4 = yb_a ? -DSM_A4 : DSM_A4, f5 = yb_a ? -DSM_A5 : DSM_A5;
    always @(posedge clk) begin
        ui <= p_next >>> DSM_KSHIFT;
        if (rst) begin
            s1a <= 0; s2a <= 0; s3a <= 0; s4a <= 0; s5a <= 0; s1b <= 0; s2b <= 0; s3b <= 0; s4b <= 0; s5b <= 0;
        end else begin
            // $signed: a part-select is unsigned, which would zero-extend the narrower state below it
            s1b <= s1a + ui + $signed(f1[DSM_W1-1:0]);
            s2b <= s2a + s1a + $signed(f2[DSM_W2-1:0]);
            s3b <= s3a + s2a + $signed(f3[DSM_W3-1:0]);
            s4b <= s4a + s3a + $signed(f4[DSM_W4-1:0]);
            s5b <= s5a + s4a + $signed(f5[DSM_W5-1:0]);
            s1a <= s1b; s2a <= s2b; s3a <= s3b; s4a <= s4b; s5a <= s5b;
            if (!cs) yl <= yb_a; else yr <= yb_a;
        end
    end
    initial begin yl = 0; yr = 0; end
endmodule
`default_nettype wire
