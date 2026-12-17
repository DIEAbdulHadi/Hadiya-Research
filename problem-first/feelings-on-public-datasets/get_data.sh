#!/bin/sh
# GoEmotions (Demszky et al., ACL 2020), the full rater-level release, from Google's own storage.
set -e
mkdir -p data
for i in 1 2 3; do curl -sL -o data/goemotions_$i.csv https://storage.googleapis.com/gresearch/goemotions/data/full_dataset/goemotions_$i.csv; done
curl -sL -o data/ekman_mapping.json https://raw.githubusercontent.com/google-research/google-research/master/goemotions/data/ekman_mapping.json
