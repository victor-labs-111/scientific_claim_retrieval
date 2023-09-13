#!/bin/bash
# scifact data, link from the allenai/scifact readme
mkdir -p data
cd data
wget https://scifact.s3-us-west-2.amazonaws.com/release/latest/data.tar.gz
tar xzf data.tar.gz
mv data scifact
rm data.tar.gz
