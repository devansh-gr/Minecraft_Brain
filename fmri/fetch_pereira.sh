#!/bin/sh
# Pereira 2018 subjects with both sentence experiments (384 and 243). Keeps only the two sentence files.
set -e
cd "$(dirname "$0")/data"
for s in P01:5duv9fgigrzx817 M04:q8qeuf5johz0ic1 M07:jvtxgv4oplqgmix M15:xlijoxhgcm39z6v M02:n5yfb2cupd9zmwk; do
  n=${s%%:*}; id=${s##*:}
  if [ -f $n/examples_243sentences.mat ] && [ -f $n/examples_384sentences.mat ]; then continue; fi
  until curl -sfL --retry 5 -C - -o $n.tar "https://www.dropbox.com/s/$id/$n.tar?dl=1" && tar -tf $n.tar >/dev/null 2>&1; do
    echo "$n retry"; sleep 5
  done
  tar -xf $n.tar $n/examples_384sentences.mat $n/examples_243sentences.mat
  rm $n.tar; echo "$n done"
done
