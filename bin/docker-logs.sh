#!/bin/bash

set -euo pipefail

txtred='\e[0;31m'
txtgrn='\e[0;32m'
txtwht='\e[0;37m'

usage() {
  echo "Usage: $0 [--scrapper | --mongodb | --rmq]"
  echo "Possible parameters: --scrapper, --mongodb, --rmq"
}

if [[ -z "${1:-}" ]]; then
  echo "this script needs a parameter."
  usage
  exit 1
fi

case "$1" in
  --scrapper)
    if docker logs websfp-scrapper 2>&1 | grep 'Pipeline finished'; then
      echo -e "Scrapper •••••••••••••••••••••••• ${txtgrn}FINISHED${txtwht}"
    else
      echo -e "Scrapper •••••••••••••••••••••••• ${txtred}NOT FINISHED${txtwht}"
    fi
    ;;
  --mongodb)
    if docker logs websfp-mongodb 2>&1 | grep 'Waiting for connections|waiting for connections on port'; then
      echo -e "MongoDB •••••••••••••••••••••••• ${txtgrn}FINISHED${txtwht}"
    else
      echo -e "MongoDB •••••••••••••••••••••••• ${txtred}NOT FINISHED${txtwht}"
    fi
    ;;
  --rmq)
    if docker logs websfp-rmq 2>&1 | grep 'Server startup complete'; then
      echo -e "RabbitMQ •••••••••••••••••••••••• ${txtgrn}FINISHED${txtwht}"
    else
      echo -e "RabbitMQ •••••••••••••••••••••••• ${txtred}NOT FINISHED${txtwht}"
    fi
    ;;
  *)
    echo -e "${txtred}Parameter '$1' does not exist...${txtwht}"
    usage
    exit 1
    ;;
esac