// SPDX-License-Identifier: LGPL-2.1-only
// Copyright (c) 2026 HT DigiModes Lab
#ifndef HTD_CODEC2_1600_H
#define HTD_CODEC2_1600_H
#include "codec2_mod.h"

enum { CODEC2_1600_SAMPLES = 320, CODEC2_1600_BYTES = 8 };
void codec2_mod_encode_1600(codec2_encoder_t *c2, uint8_t bits[CODEC2_1600_BYTES],
                           const int16_t speech[CODEC2_1600_SAMPLES]);
void codec2_mod_decode_1600(codec2_decoder_t *c2, int16_t speech[CODEC2_1600_SAMPLES],
                           const uint8_t bits[CODEC2_1600_BYTES]);
#endif
