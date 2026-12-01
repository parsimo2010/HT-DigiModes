// SPDX-License-Identifier: LGPL-2.1-only
// Copyright (c) 2010–2013 David Rowe
// Copyright (c) 2026 HT DigiModes Lab
// 1600 bit/s frame layout and scalar codebooks from Codec2 1.2.0
// (06d4c11e699b0351765f10398abb4f663a984f36), adapted to Codec2-mod's
// allocation-free encoder and decoder state. This unit is part of the LGPL
// library, not the MIT firmware. See the pinned Codec2-mod LICENSE.
#include "codec2_1600.h"
#include "analysis.h"
#include "interp.h"
#include "lpc.h"
#include "quantise.h"
#include "synthesis.h"

static const uint8_t widths[LPC_ORD] = {4,4,4,4,4,4,4,3,3,2};
static const uint16_t lsp_hz[LPC_ORD][16] = {
	{225, 250, 275, 300, 325, 350, 375, 400, 425, 450, 475, 500, 525, 550, 575, 600},
	{325, 350, 375, 400, 425, 450, 475, 500, 525, 550, 575, 600, 625, 650, 675, 700},
	{500, 550, 600, 650, 700, 750, 800, 850, 900, 950, 1000, 1050, 1100, 1150, 1200, 1250},
	{700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200},
	{950, 1050, 1150, 1250, 1350, 1450, 1550, 1650, 1750, 1850, 1950, 2050, 2150, 2250, 2350, 2450},
	{1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600},
	{1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000},
	{2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000},
	{2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200},
	{2900, 3100, 3300, 3500},
};

_Static_assert(4 * N_SAMP == CODEC2_1600_SAMPLES && LPC_ORD == 10 &&
               WO_BITS == 7 && E_BITS == 5, "Codec2 1600 framing");

void codec2_mod_encode_1600(codec2_encoder_t *c2, uint8_t bits[8], const int16_t speech[320])
{
	model_t model = {0};
	float ak[LPC_ORD + 1], lsp[LPC_ORD], e;
	unsigned bit = 0;
	memset(bits, 0, CODEC2_1600_BYTES);
	for (unsigned i = 0; i < 4; i++) {
		analyse_one_frame(c2, &model, speech + i * N_SAMP);
		pack(bits, &bit, model.voiced, 1);
		if (i & 1u) {
			pack(bits, &bit, encode_Wo(model.Wo, WO_BITS), WO_BITS);
			speech_to_uq_lsps(c2, lsp, ak, &e, c2->Sn, c2->w);
			pack(bits, &bit, encode_energy(e, E_BITS), E_BITS);
		}
	}
	for (unsigned i = 0; i < LPC_ORD; i++) {
		float hz = lsp[i] * (4000.0f / (float)M_PI);
		float error = 1e9f;
		unsigned closest = 0;
		for (unsigned j = 0; j < (1u << widths[i]); j++) {
			float d = fabsf(hz - lsp_hz[i][j]);
			if (d < error) {
				error = d;
				closest = j;
			}
		}
		pack(bits, &bit, closest, widths[i]);
	}
}

static void stabilize(float lsp[LPC_ORD])
{
	// Independently quantized neighboring poles may cross. Sort only the
	// rare crossed pair, then give the roots room before converting to LPC.
	for (unsigned i = 1; i < LPC_ORD; i++) {
		float v = lsp[i];
		unsigned j = i;
		while (j && lsp[j - 1] > v) {
			lsp[j] = lsp[j - 1];
			j--;
		}
		lsp[j] = v;
	}
	for (unsigned i = 1; i < LPC_ORD; i++) {
		float gap = (i < 4 ? 50.0f : 100.0f) * ((float)M_PI / 4000.0f);
		if (lsp[i] - lsp[i - 1] < gap)
			lsp[i] = lsp[i - 1] + gap;
	}
}

void codec2_mod_decode_1600(codec2_decoder_t *c2, int16_t speech[320], const uint8_t bits[8])
{
	model_t model[4] = {0};
	float lsp[LPC_ORD], interpolated[LPC_ORD], e[4], ak[LPC_ORD + 1];
	complex_t Aw[FFT_ENC / 2 + 1];
	float A2[FFT_ENC / 2];
	unsigned bit = 0;
	for (unsigned i = 0; i < 4; i++) {
		model[i].voiced = unpack(bits, &bit, 1);
		if (i & 1u) {
			model[i].Wo = decode_Wo(unpack(bits, &bit, WO_BITS), WO_BITS);
			model[i].L = M_PI / model[i].Wo;
			e[i] = decode_energy(unpack(bits, &bit, E_BITS), E_BITS);
		}
	}
	for (unsigned i = 0; i < LPC_ORD; i++) {
		unsigned j = unpack(bits, &bit, widths[i]);
		lsp[i] = lsp_hz[i][j] * ((float)M_PI / 4000.0f);
	}
	stabilize(lsp);
	interp_Wo(model, &c2->prev_model_dec, model + 1);
	interp_Wo(model + 2, model + 1, model + 3);
	e[0] = interp_energy(c2->prev_e_dec, e[1]);
	e[2] = interp_energy(e[1], e[3]);
	for (unsigned i = 0; i < 4; i++) {
		float w = 0.25f * (i + 1);
		for (unsigned j = 0; j < LPC_ORD; j++)
			interpolated[j] = c2->prev_lsps_dec[j] + w * (lsp[j] - c2->prev_lsps_dec[j]);
		lsp_to_lpc(interpolated, ak);
		aks_to_mag2(c2, ak, model + i, e[i], Aw, A2);
		apply_lpc_correction(model + i);
		synthesise_one_frame(c2, speech + i * N_SAMP, model + i, Aw, 1.0f);
	}
	c2->prev_model_dec = model[3];
	c2->prev_e_dec = e[3];
	memcpy(c2->prev_lsps_dec, lsp, sizeof lsp);
}
