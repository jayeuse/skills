#!/usr/bin/env bash
# Office sites with a private name. Usage: bash certs.sh app.company.internal
# First run: makes a certificate authority that can sign this one name only, the server
# certificate, and the trust page. Later runs: renew the certificate near expiry.
set -euo pipefail
cd "$(dirname "$0")"

name=${1:?usage: bash certs.sh <private name, for example app.company.internal>}
[[ $name =~ ^([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+(internal|local|home\.arpa)$ ]] ||
  { echo "Use a lowercase private name ending in .internal, .local, or .home.arpa" >&2; exit 2; }

umask 077
mkdir -p certs/ca certs/tls certs/trust
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

new_key() { openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out "$1" 2>/dev/null; }
sign() { # <csr> <ca.crt> <ca.key> <days> <extensions> <out>
  openssl x509 -req -in "$1" -CA "$2" -CAkey "$3" -days "$4" -extfile "$5" \
    -set_serial "0x$(openssl rand -hex 16)" -out "$6" 2>/dev/null
}

if [ ! -f certs/ca/root.crt ]; then
  [ ! -f certs/tls/server.crt ] ||
    { echo "A certificate exists but its authority is missing. Restore certs/ca from backup." >&2; exit 2; }
  new_key "$work/root.key"
  openssl req -x509 -new -key "$work/root.key" -days 7300 -subj "/CN=Local root ($name)" \
    -addext "basicConstraints=critical,CA:true,pathlen:1" \
    -addext "keyUsage=critical,keyCertSign,cRLSign" -out "$work/root.crt"
  new_key "$work/issuer.key"
  openssl req -new -key "$work/issuer.key" -subj "/CN=Local issuer ($name)" -out "$work/issuer.csr"
  printf '%s\n' \
    "basicConstraints=critical,CA:true,pathlen:0" \
    "keyUsage=critical,keyCertSign,cRLSign" \
    "extendedKeyUsage=serverAuth" \
    "nameConstraints=critical,permitted;DNS:$name,excluded;IP:0.0.0.0/0.0.0.0,excluded;IP:0:0:0:0:0:0:0:0/0:0:0:0:0:0:0:0" \
    > "$work/issuer.ext"
  sign "$work/issuer.csr" "$work/root.crt" "$work/root.key" 7300 "$work/issuer.ext" "$work/issuer.crt"
  cp "$work/issuer.key" "$work/issuer.crt" certs/ca/
  cp "$work/root.crt" certs/ca/ # last: its presence means the authority is complete
  # root.key is deleted with $work, so nobody can ever make another issuer.
fi

valid_for_name() {
  openssl verify -CAfile certs/ca/root.crt -untrusted certs/ca/issuer.crt \
    -verify_hostname "$name" "$1" > /dev/null 2>&1
}

if [ ! -f certs/tls/server.crt ] || ! valid_for_name certs/tls/server.crt ||
  ! openssl x509 -in certs/tls/server.crt -noout -checkend $((30 * 86400)) > /dev/null; then
  new_key "$work/server.key"
  openssl req -new -key "$work/server.key" -subj "/CN=$name" -out "$work/server.csr"
  printf '%s\n' \
    "basicConstraints=critical,CA:false" \
    "keyUsage=critical,digitalSignature" \
    "extendedKeyUsage=serverAuth" \
    "subjectAltName=DNS:$name" > "$work/server.ext"
  sign "$work/server.csr" certs/ca/issuer.crt certs/ca/issuer.key 397 "$work/server.ext" "$work/server.crt"
  valid_for_name "$work/server.crt" ||
    { echo "This authority was made for another name. Devices trust it for that name only." >&2; exit 2; }
  cat "$work/server.crt" certs/ca/issuer.crt > certs/tls/server.crt
  cp "$work/server.key" certs/tls/server.key
  echo "Issued a certificate for $name."
  if command -v docker > /dev/null && [ -n "$(docker compose ps -q caddy 2>/dev/null)" ]; then
    docker compose restart caddy # a reload does not read changed certificate files
  fi
fi

# Public files only. This is the only certificate folder that is ever served.
openssl x509 -in certs/ca/root.crt -outform DER -out certs/trust/ca.crt
code=$(openssl x509 -in certs/ca/root.crt -noout -fingerprint -sha256 | cut -d= -f2)
hex=$(printf '%s' "$code" | tr -d ':')
uuid() { printf '%s-%s-%s-%s-%s' "${1:0:8}" "${1:8:4}" "${1:12:4}" "${1:16:4}" "${1:20:12}"; }
cat > certs/trust/ca.mobileconfig <<PROFILE
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>PayloadType</key><string>Configuration</string>
  <key>PayloadVersion</key><integer>1</integer>
  <key>PayloadIdentifier</key><string>$name.trust</string>
  <key>PayloadUUID</key><string>$(uuid "${hex:0:32}")</string>
  <key>PayloadDisplayName</key><string>$name</string>
  <key>PayloadContent</key><array><dict>
    <key>PayloadType</key><string>com.apple.security.root</string>
    <key>PayloadVersion</key><integer>1</integer>
    <key>PayloadIdentifier</key><string>$name.trust.root</string>
    <key>PayloadUUID</key><string>$(uuid "${hex:32:32}")</string>
    <key>PayloadDisplayName</key><string>Local root ($name)</string>
    <key>PayloadContent</key><data>$(base64 -w0 certs/trust/ca.crt)</data>
  </dict></array>
</dict></plist>
PROFILE
sed -e "s/{{NAME}}/$name/g" -e "s/{{CODE}}/$code/g" caddy/trust-page.html > certs/trust/index.html
chmod 644 certs/trust/*
chmod 755 certs/trust
echo "Security code: $code"
echo "Devices set up trust at: http://$name/trust/"
