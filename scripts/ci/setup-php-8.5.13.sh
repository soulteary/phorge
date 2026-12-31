#!/usr/bin/env bash
# For ephemeral Ubuntu 24.04 GitHub-hosted Linux runners only.
# setup-php resolves patch input to major.minor. The qualification jobs
# require the actual CLI and extension build for the exact reviewed patch.
set -euo pipefail

if [[ ${RUNNER_ENVIRONMENT:-} != github-hosted || ${RUNNER_OS:-} != Linux ]] ||
   ! grep -qx 'VERSION_ID="24.04"' /etc/os-release; then
  echo "This setup requires the GitHub-hosted ubuntu-24.04 image." >&2
  exit 1
fi

work=$(mktemp -d)
image="phorge-php-ci:8.5.13-${GITHUB_RUN_ID:?}-${GITHUB_RUN_ATTEMPT:?}"
trap 'rm -rf -- "$work"' EXIT
# No repository build context or credentials are passed to the build.
docker build -t "$image" - <<'BUILD'
FROM php:8.5.13-cli-bookworm@sha256:7594f2ba7a3bfef73dbf26d92b26d7247165a46040dc1950f015a9beb1242ccf
RUN set -eux; \
    test "$(php -r 'echo PHP_VERSION;')" = 8.5.13; \
    echo '607602acaf0c3061818e9916ec44a058e8b3d43959a83862b9cd3ec7bf5b785f  /usr/src/php.tar.xz' | sha256sum -c -; \
    sed -i 's|http://deb.debian.org/|https://deb.debian.org/|g' /etc/apt/sources.list.d/debian.sources; \
    apt-get -o Acquire::Retries=3 update; \
    apt-get install -y --no-install-recommends libzip-dev libfreetype6-dev libjpeg62-turbo-dev libpng-dev; \
    docker-php-ext-configure gd --with-jpeg --with-freetype; \
    docker-php-ext-install -j2 mysqli gd zip pcntl; \
    php -m; \
    mkdir -p /out/ext; cp /usr/local/bin/php /out/php; \
    for ext in mysqli gd zip pcntl sodium; do cp "$(php-config --extension-dir)/$ext.so" /out/ext/; done; \
    ldd /out/php; ldd /out/ext/*.so
BUILD
docker run --rm --network none --entrypoint tar "$image" -C /out -cf - php ext |
  tar -C "$work" --no-same-owner -xf -

sudo apt-get update -qq
sudo apt-get install -y --no-install-recommends \
  libonig5 libsqlite3-0 libcurl4t64 libzip4t64 libjpeg62 libpng16-16t64 \
  libfreetype6 libxml2 libreadline8t64 libargon2-1 libsodium23 libssl3t64 \
  liblzma5 libbz2-1.0 libedit2 zlib1g

prefix=/opt/phorge/php-8.5.13
sudo install -d -m 0755 "$prefix/ext" /usr/local/etc/php/conf.d
sudo install -m 0755 "$work/php" "$prefix/php"
sudo install -m 0644 "$work"/ext/*.so "$prefix/ext/"
cat >"$work/phorge.ini" <<'INI'
extension_dir=/opt/phorge/php-8.5.13/ext
extension=mysqli
extension=gd
extension=zip
extension=pcntl
extension=sodium
date.timezone=UTC
memory_limit=-1
; Keep diagnostics out of machine-readable CLI output.
display_errors=stderr
opcache.enable_cli=0
opcache.jit=disable
opcache.jit_buffer_size=0
INI
sudo install -m 0644 "$work/phorge.ini" /usr/local/etc/php/conf.d/99-phorge.ini

# The owner checks /usr/bin/php directly and records the real executable.
sudo update-alternatives --install /usr/bin/php php "$prefix/php" 200
sudo update-alternatives --set php "$prefix/php"
hash -r
test "$(readlink -f "$(command -v php)")" = "$prefix/php"
/usr/bin/php <<'PHP'
<?php
if (PHP_VERSION !== "8.5.13" || PHP_SAPI !== "cli" ||
    realpath(PHP_BINARY) !== "/opt/phorge/php-8.5.13/php" ||
    ini_get("display_errors") !== "stderr" ||
    ini_get("opcache.jit") !== "disable" ||
    ini_get("opcache.jit_buffer_size") !== "0" ||
    ini_get("opcache.enable_cli") !== "0") {
    throw new RuntimeException("Unexpected PHP runtime or JIT configuration");
}
foreach (["mysqli", "mbstring", "curl", "gd", "zip", "dom", "xmlreader",
          "xmlwriter", "pcntl", "posix", "sodium"] as $ext) {
    if (!extension_loaded($ext)) {
        throw new RuntimeException("Missing extension: ".$ext);
    }
}
echo PHP_VERSION, " ", PHP_BINARY, PHP_EOL;
PHP
sha256sum "$prefix/php"
