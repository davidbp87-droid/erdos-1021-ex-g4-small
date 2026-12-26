#!/bin/sh
# Reproduce exact ex(10,G4) (and n=11 attempt) + verification. nice -n 10.
set -e
cd "$(dirname "$0")"
nice -n 10 python3 solve1021.py 10 > solve1021.log
cat solve1021.log
cp results1021_pilot.json results1021.json
nice -n 10 python3 verify.py results1021.json
