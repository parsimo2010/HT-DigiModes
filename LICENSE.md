# HT-DigiModes licensing

HT-DigiModes is a mixed-license repository. The MIT license covers original lab work written outside the Codec2-derived component. It does not replace the licenses on borrowed code or on the libraries linked into the firmware.

| Component | License and provenance |
| --- | --- |
| Original lab code, tools, tests, and documentation | [MIT](LICENSES/MIT.txt), copyright HT DigiModes Lab. |
| [RadioFoundry patches](firmware/radiofoundry) | [MIT](LICENSES/MIT.txt) for both the original lab changes and the RadioFoundry portions. RadioFoundry retains its copyright and notices. See its pinned [license](https://github.com/RadioFoundry/RadioFoundry/blob/bac4b209cd8ade5de3040ed7df11753b9e0ceacc/LICENSE), [authors](https://github.com/RadioFoundry/RadioFoundry/blob/bac4b209cd8ade5de3040ed7df11753b9e0ceacc/AUTHORS), and [contributors](https://github.com/RadioFoundry/RadioFoundry/blob/bac4b209cd8ade5de3040ed7df11753b9e0ceacc/CONTRIBUTORS). |
| [1600 bit/s Codec2 extension](firmware/codec2-mod) | [LGPL-2.1-only](LICENSES/LGPL-2.1-only.txt), as marked in both files. The lab adapted the 1600 frame layout and scalar codebooks from [Codec2 1.2.0](https://github.com/drowe67/codec2/tree/06d4c11e699b0351765f10398abb4f663a984f36) to Codec2-mod on December 1, 2026. The extension keeps the original attribution and the LGPL terms. |
| [Codec2-mod](https://github.com/M17-Project/Codec2-mod/tree/7c334283794fa6304dc014f12df70afc8393143a) | The build fetches this separate, pinned LGPL-2.1 library. Its KISS FFT files are BSD-3-Clause, as marked upstream. See the notice below. |
| GNU Radio/gr-m17 and RADE | External references, not bundled in the HT-DigiModes firmware. The lab's [M17 fixture](notes/m17-reference.md) records output data from an external gr-m17 loopback, not gr-m17 source. |

[REUSE.toml](REUSE.toml) records SPDX licensing for tracked files that lack complete inline notices. [The upstream lock](notes/upstream-lock.md) records source revisions.

## DM-1701 firmware downloads

The application-only [v0.1.4 release](https://github.com/parsimo2010/HT-DigiModes/releases/tag/v0.1.4) uses RadioFoundry under MIT and statically links the LGPL-2.1 Codec2-mod library with the lab's LGPL-2.1-only 1600 extension. The linked image is not an MIT-only download. RadioFoundry's bundled dependencies also retain their respective licenses.

The same release provides `dm1701-m17-v0.1.4-source.tar.gz` and `SHA256SUMS`. The archive contains the pinned RadioFoundry and Codec2-mod sources and dependencies, their notices, the 1600 extension, and `SOURCE-REVISIONS.txt`. On native Linux with the toolchain specified in the archive, use `./rebuild.sh .` at the archive root. To relink, modify the codec source or select a replacement library as described in the archive's `README.txt`. The application-only binary and corresponding source do not include a stock AMBE codec, factory firmware, or private calibration.

Keep the applicable notices and corresponding source and relink materials with redistributed firmware. See [LGPL 2.1](LICENSES/LGPL-2.1-only.txt), in particular section 6, for the terms for linked executables.

### KISS FFT notice for firmware downloads

```text
Copyright (c) 2003-2010, Mark Borgerding. All rights reserved.

Redistribution and use in source and binary forms, with or without modification,
are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice,
this list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice,
this list of conditions and the following disclaimer in the documentation
and/or other materials provided with the distribution.

3. Neither the name of the copyright holder nor the names of its contributors
may be used to endorse or promote products derived from this software without
specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE
LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE
USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```
