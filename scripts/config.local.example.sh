#!/usr/bin/env bash
# FOTO per-device configuration
#
# Copy this file to config.local.sh and edit the copy:
#   cp scripts/config.local.example.sh scripts/config.local.sh
#
# config.local.sh is ignored by Git. Keep private coordinates and machine-specific
# settings here, not in the tracked config.sh.
#
# Coordinates are rounded to one decimal place before being sent to Open-Meteo.
FOTO_LAT="${FOTO_LAT:-51.5074}"
FOTO_LON="${FOTO_LON:--0.1278}"

# Optional machine-specific settings can go here too, using the same pattern:
# FOTO_NIGHT_HOUR="${FOTO_NIGHT_HOUR:-22}"
