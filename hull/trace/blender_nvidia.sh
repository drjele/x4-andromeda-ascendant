#!/bin/bash
# usage: blender_nvidia.sh <blender arguments after -b>   (2026-12-29) background Blender with EEVEE on the NVIDIA card. With DISPLAY unset (v348_ai.sh and the others) EEVEE lands on the integrated Intel one;
# the NVIDIA card is reached only through the X display, no window opens. Pictures differ slightly between the cards (RMSE 1-3%): compare versions rendered on the same one.
exec env -u WAYLAND_DISPLAY DISPLAY="${DISPLAY:-:0}" __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia nice -n 19 blender -b "$@"
