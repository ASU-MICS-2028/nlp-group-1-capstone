#!/bin/bash
# The 30 Twi test questions (#81) through Khaya's web API, run from Joseph's laptop (the API refused the agent's machine).
# Usage: bash eval/results/t-twi/khaya_curl.sh   (reads KHAYA_WEB_TOKEN from .env; 30 calls)
# Writes eval/results/t-twi/khaya_raw.tsv: qid <tab> HTTP code <tab> Khaya's reply
cd "$(dirname "$0")"
export $(grep '^KHAYA_WEB_TOKEN=' ../../../.env)
touch khaya_raw.tsv; awk -F'\t' '$2==200' khaya_raw.tsv > k.tmp && mv k.tmp khaya_raw.tsv  # keep the replies already got
ask() {
  grep -q "^$1	200	" khaya_raw.tsv && return  # already translated
  [ -n "$STOP" ] && return
  r=$(curl -s -w '\t%{http_code}' --url 'https://api.khaya.ai/translate/v1/translate' \
  -H 'accept: */*' -H 'accept-language: en-US,en;q=0.9' -H "authorization: Bearer $KHAYA_WEB_TOKEN" \
  -H 'content-type: application/json' -H 'origin: https://app.khaya.ai' -H 'priority: u=1, i' -H 'referer: https://app.khaya.ai/' \
  -H 'sec-ch-ua: "Google Chrome";v="159", "Not/A)Brand";v="8", "Chromium";v="159"' -H 'sec-ch-ua-mobile: ?0' \
  -H 'sec-ch-ua-platform: "macOS"' -H 'sec-fetch-dest: empty' -H 'sec-fetch-mode: cors' -H 'sec-fetch-site: same-site' \
  -H 'user-agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36' \
  --data-raw "$2")
  printf '%s\t%s\t%s\n' "$1" "${r##*$'\t'}" "${r%$'\t'*}" | tee -a khaya_raw.tsv
  case "${r##*$'\t'}" in 200) ;; *) STOP=1 ;; esac  # stop at the first refusal
  sleep 6
}
ask q001 '{"in": "So me MP aka biribi afa akwan so tow ho?", "lang": "twi-eng"}'
ask q002 '{"in": "Dɛn na waka afa ɔko a ɛkɔɔ so wɔ Bawku no ho?", "lang": "twi-eng"}'
ask q003 '{"in": "Dɛn na me MP dwene wɔ galamsey a ɛresɛe yɛn nsubɔnten no ho?", "lang": "twi-eng"}'
ask q005 '{"in": "Dɛn na me MP no ka faa Ghana a ɛkɔ IMF kɔhwehwɛ mmoa no ho?", "lang": "twi-eng"}'
ask q006 '{"in": "Dɛn na waka afa sika a wɔde yɛ akwahosan ho insurance nhyehyɛe no ho?", "lang": "twi-eng"}'
ask q007 '{"in": "Dɛn na me MP aka afa bosea a yɛgye firi China no ho?", "lang": "twi-eng"}'
ask q012 '{"in": "So me MP aka fertilizer a wɔde ma akuafoɔ ho asɛm?", "lang": "twi-eng"}'
ask q013 '{"in": "Dɛn na me MP aka wɔ ɛka dodow a Ghana de ho?", "lang": "twi-eng"}'
ask q016 '{"in": "So Ketu North MP no aka nsuyiri ho asɛm?", "lang": "twi-eng"}'
ask q020 '{"in": "Dɛn na Wa West MP no aka afa District Assemblies Common Fund no ho?", "lang": "twi-eng"}'
ask q025 '{"in": "Dɛn na me MP aka afa akyerɛkyerɛfo ho?", "lang": "twi-eng"}'
ask q033 '{"in": "Dɛn ne me MP gyinabea wɔ free SHS ho?", "lang": "twi-eng"}'
ask q036 '{"in": "Dɛn na waka afa asase ho nkrataa ne Lands Commission no ho?", "lang": "twi-eng"}'
ask q037 '{"in": "Dɛn na waka afa nea Auditor-General no ahu no ho?", "lang": "twi-eng"}'
ask q042 '{"in": "Dɛn na me MP no aka afa sɛnea wɔde akwan ho apam ma no ho?", "lang": "twi-eng"}'
ask q043 '{"in": "Dɛn na me MP aka afa mmerante ne mmabaa a wonni adwuma ho?", "lang": "twi-eng"}'
ask q047 '{"in": "Dɛn na waka afa ECOWAS ho?", "lang": "twi-eng"}'
ask q049 '{"in": "Dɛn na waka afa nsrahwɛ ho?", "lang": "twi-eng"}'
ask q050 '{"in": "Dɛn na me MP aka afa pɛtro bo ho?", "lang": "twi-eng"}'
ask q053 '{"in": "So waka akode a wɔde korɔn ho asɛm?", "lang": "twi-eng"}'
ask q060 '{"in": "Dɛn na Banda MP no aka afa Common Fund no ho?", "lang": "twi-eng"}'
ask q062 '{"in": "Dɛn na me MP aka afa Black Stars ne bɔɔlbɔ ho?", "lang": "twi-eng"}'
ask q066 '{"in": "Dɛn na waka afa akwanhyia a ɛkɔ so wɔ akwan so ho?", "lang": "twi-eng"}'
ask q068 '{"in": "Dɛn na me MP aka afa dumsor ho?", "lang": "twi-eng"}'
ask q070 '{"in": "Dɛn na Ellembelle MP no aka afa nnwuma nketewa ho?", "lang": "twi-eng"}'
ask q072 '{"in": "Dɛn na waka afa kokoo akuafo ne COCOBOD ho?", "lang": "twi-eng"}'
ask q082 '{"in": "Dɛn na Bimbilla MP no aka afa nyarewa te sɛ malaria ho?", "lang": "twi-eng"}'
ask q083 '{"in": "Dɛn na me MP no aka afa nsu pa a wɔnom ho?", "lang": "twi-eng"}'
ask q086 '{"in": "So waka kwae ne wim nsakrae ho asɛm?", "lang": "twi-eng"}'
ask q090 '{"in": "So Zebilla MP no aka dan ka ne afiewuranom ho asɛm?", "lang": "twi-eng"}'
