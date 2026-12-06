#!/usr/bin/env bash
exec bash "$(dirname "$(readlink -f "$0")")/../../tools/cargo-vendor-tarballer.sh" "$@"
