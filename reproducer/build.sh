#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p .build
xcrun swiftc -O -warnings-as-errors -parse-as-library reproducer/Source.swift -o .build/Source
.build/Source --self-test
