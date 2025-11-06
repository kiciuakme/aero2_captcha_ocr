#!/bin/bash

cd ${0%/*}
cn=$(ls -1 true_samples_named | wc -l)
cu=$(ls -1 true_samples_unnamed | wc -l)

echo named $cn
echo unnamed $cu
echo ratio $(echo "$cn / ( $cn + $cu )" | bc -l)
