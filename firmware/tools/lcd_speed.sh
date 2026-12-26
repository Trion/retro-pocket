#!/bin/sh
# usage: lcd_speed.sh MHz   restart the screen driver at another SPI speed (until the next reboot)
HZ=$(($1 * 1000000)); O=/sys/kernel/config/device-tree/overlays/LCDSPEED
printf '/dts-v1/;\n/plugin/;\n&{/spi@ff500000/fbtft@0}{ spi-max-frequency = <%d>; };\n' $HZ > /tmp/s.dts
dtc -q -I dts -O dtb /tmp/s.dts -o /tmp/s.dtbo || exit 1
D=/sys/bus/platform/drivers/rockchip-spi
echo ff500000.spi > $D/unbind; sleep 1
[ -d $O ] && { echo 0 > $O/status; rmdir $O; }
mkdir $O; cat /tmp/s.dtbo > $O/dtbo; echo 1 > $O/status
echo ff500000.spi > $D/bind; sleep 1
dmesg | grep "graphics fb0" | tail -1
