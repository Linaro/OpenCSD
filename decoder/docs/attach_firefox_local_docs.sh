#!/usr/bin/env bash
#
# Copyright (c) 2026, Arm Limited. All Rights Reserved.
#
# Redistribution and use in source and binary forms, with or without modification,
# are permitted provided that the following conditions are met:
#
# 1. Redistributions of source code must retain the above copyright notice,
#    this list of conditions and the following disclaimer.
# 2. Redistributions in binary form must reproduce the above copyright notice,
#    this list of conditions and the following disclaimer in the documentation
#    and/or other materials provided with the distribution.
# 3. Neither the name of the copyright holder nor the names of its contributors
#    may be used to endorse or promote products derived from this software without
#    specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND
# ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED.
# IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT,
# INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING,
# BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
# DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF
# LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE
# OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED
# OF THE POSSIBILITY OF SUCH DAMAGE.

set -euo pipefail

if (( $# > 2 )); then
    echo "Usage: $0 [port (1-65535)] [browser] or $0 [browser]" >&2
    exit 2
fi

port=8765
browser=firefox
if (( $# > 0 )); then
    if [[ $1 =~ ^[0-9]+$ ]]; then
        port=$1
        browser=${2:-firefox}
    elif (( $# == 1 )); then
        browser=$1
    else
        echo "Usage: $0 [port (1-65535)] [browser] or $0 [browser]" >&2
        exit 2
    fi
fi

if [[ ! $port =~ ^[0-9]+$ ]] || (( 10#$port < 1 || 10#$port > 65535 )); then
    echo "Usage: $0 [port (1-65535)] [browser] or $0 [browser]" >&2
    exit 2
fi

if ! command -v "$browser" >/dev/null 2>&1; then
    echo "Browser '$browser' is not available on PATH." >&2
    exit 1
fi

if [[ $browser == firefox ]]; then
    exec "$browser" --new-tab "http://127.0.0.1:$port/"
fi
exec "$browser" "http://127.0.0.1:$port/"
