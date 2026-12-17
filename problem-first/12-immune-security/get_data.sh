#!/bin/sh
# NSL-KDD (Tavallaee et al. 2009), copy in github.com/defcom17/NSL_KDD;
# sha256 KDDTrain+.txt 1b86d2f957b33082081bba410fe129b475efebcc13c9014c3f447c8271aadf95
# sha256 KDDTest+.txt  fa46b0935342616aa83b7c2578db355b6a7aaabbc492248172c7a1e8b7ab8f84
# UNSW-NB15 (Moustafa and Slay 2015), re-encoded partitions in github.com/InitRoot/UNSW_NB15 (commit 25ba1b2).
set -e
mkdir -p data/nslkdd data/unsw
curl -sL -o data/nslkdd/KDDTrain+.txt "https://raw.githubusercontent.com/defcom17/NSL_KDD/master/KDDTrain%2B.txt"
curl -sL -o data/nslkdd/KDDTest+.txt "https://raw.githubusercontent.com/defcom17/NSL_KDD/master/KDDTest%2B.txt"
curl -sL -o data/unsw/UNSW_NB15.zip "https://raw.githubusercontent.com/InitRoot/UNSW_NB15/25ba1b2c22a53fff8f6ec06b65c83cc6dab60bec/UNSW_NB15.zip"
# pip install scikit-learn numpy
# python3 immune_nslkdd.py data/nslkdd results/nslkdd_v2.json      (about 4 minutes on 4 cores)
# python3 immune_unsw.py data/unsw/UNSW_NB15.zip results/unsw.json  (about 10 minutes)
