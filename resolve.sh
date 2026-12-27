#!/bin/sh
# Resolve a synthetic instruction address without generating a crash.
set -eu
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cc -g -O0 -fno-inline -o "$tmp/demo" example.c
address=$(nm -n "$tmp/demo" | awk '$3=="apply_mode" {print "0x"$1}')
test -n "$address"
addr2line -f -e "$tmp/demo" "$address"
