#!/bin/tcsh

echo 'Start to reload autogen entities'

setenv HA_CONFIG_DIR `sh -c 'for d in /config /ha_config /homeassistant; do [ -f "$d/configuration.yaml" ] && echo "$d" && exit 0; done; find / -maxdepth 3 -name configuration.yaml -print 2>/dev/null | head -n 1 | xargs dirname'`

if ( "$HA_CONFIG_DIR" == "" ) then
  echo 'Cannot find Home Assistant configuration.yaml'
  exit 1
endif

set TOKEN = `tr -d '\r\n' < "$HA_CONFIG_DIR/tools/ha/.ha_token"`

curl -sS -o /dev/null -X POST \
  http://192.168.1.8:8123/api/services/script/reload_autogen_entity \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'

echo 'Reload done.'
exit 0