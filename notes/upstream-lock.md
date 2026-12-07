# Upstream versions and license provenance

Source revisions below were resolved with `git ls-remote <URL> HEAD` on 2026-11-24. The run records below give the toolchains and results for the two M17-track checkouts.

| Project | URL | Commit hash | License / linked dependencies | Install/test notes |
|---|---|---|---|---|
| RadioFoundry | https://github.com/RadioFoundry/RadioFoundry | `bac4b209cd8ade5de3040ed7df11753b9e0ceacc` | MIT; stock AMBE local only | [DM-1701 build, checksum and host tests](dm1701-build.md) |
| gr-m17 | https://github.com/M17-Project/gr-m17 | `c6ec482121f964d446fab4e247916b0942f6d4b2` | GPL-3.0-or-later, submodules separately licensed | [GNU Radio 3.10.12.0 loopbacks and vectors](m17-reference.md) |
| RADE | https://github.com/drowe67/radae | `0415e8cfcdae07f3d74ba36fd162c130d37991a2` | Inspect exact file licenses | Not installed or tested here |

The DM-1701 build pins the separate LGPL-2.1 Codec2-mod library at
[7c33428](https://github.com/M17-Project/Codec2-mod/tree/7c334283794fa6304dc014f12df70afc8393143a).
Its KISS FFT files retain BSD-3-Clause. The lab's LGPL-2.1-only 1600 extension uses the frame layout
and scalar codebooks from Codec2 1.2.0 at
[`06d4c11`](https://github.com/drowe67/codec2/tree/06d4c11e699b0351765f10398abb4f663a984f36).
See the [component licenses](../LICENSE.md) and [v0.1.4 release build](dm1701-m17-v0.1.4.md).
