#!/bin/bash

set -euo pipefail

if [[ -z $1 ]];
then
  echo "this script takes an argument, the container u want to see logs"
  echo "possible parameters : scrapper, rmq (rabbitmq), mongodb"
  exit 1
else
  echo "parameter passed: $1"
fi

docker logs websfp-"$1"
