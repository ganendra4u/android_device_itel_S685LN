#!/system/bin/sh
# SPDX-License-Identifier: Apache-2.0

set --
while IFS= read -r module; do
    case "$module" in
        ''|'#'*) continue ;;
    esac
    set -- "$@" "$module"
done < /lib/modules/modules.load.recovery

/system/bin/modprobe -a -d /lib/modules "$@"
