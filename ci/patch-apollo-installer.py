#!/usr/bin/env python3
"""Patch the LawRun sm8250 installer for an apollo-only TEST build.

Run with the extracted installer as the working directory:
    python3 ci/patch-apollo-installer.py .

Changes, all assert-checked so a silent miss fails the build:
 1. anykernel.sh: device.name1=apollo, device.name2=apolloin, is_slot_device=0
 2. LawRun-Kernel/Check/apollo marker, added to the "Default Build" branch
 3. that branch also moves kernel/Old/dtbo.img to $home for flash_dtbo
 4. FinalInstallation.sh: flash_dtbo is called on the Magisk path too
"""
import os
import re
import sys

root = sys.argv[1] if len(sys.argv) > 1 else "."
os.chdir(root)

# 1. anykernel.sh device properties
ak = open("anykernel.sh").read()
ak2 = re.sub(r"^device\.name1=.*$", "device.name1=apollo", ak, count=1, flags=re.M)
ak2 = re.sub(r"^device\.name2=.*$", "device.name2=apolloin", ak2, count=1, flags=re.M)
ak2 = re.sub(r"^is_slot_device=.*$", "is_slot_device=0", ak2, count=1, flags=re.M)
assert ak2 != ak, "anykernel.sh properties not found"
open("anykernel.sh", "w").write(ak2)

# 2 + 3. LawRun.sh: apollo marker in the default-build branch, and the dtbo move
p = "LawRun-Kernel/Setup/LawRun.sh"
s = open(p).read()
old = (
    'if [ -d /tmp/anykernel/LawRun-Kernel/Check/realme ] || [ -d /tmp/anykernel/LawRun-Kernel/Check/miatoll ] '
    '|| [ -d /tmp/anykernel/LawRun-Kernel/Check/davinci ] || [ -d /tmp/anykernel/LawRun-Kernel/Check/cepheus ] '
    '|| [ -d /tmp/anykernel/LawRun-Kernel/Check/surya ] || [ -d /tmp/anykernel/LawRun-Kernel/Check/sweet ] '
    '|| [ -d /tmp/anykernel/LawRun-Kernel/Check/alioth ];then\n'
    '\n'
    'ui_print "Default Build"\n'
    '\tmv /tmp/anykernel/LawRun-Kernel/kernel/Old/Image.gz-dtb $home;'
)
assert old in s, "LawRun.sh default-build anchor not found"
new = old.replace(
    'if [ -d /tmp/anykernel/LawRun-Kernel/Check/realme ]',
    'if [ -d /tmp/anykernel/LawRun-Kernel/Check/apollo ] || [ -d /tmp/anykernel/LawRun-Kernel/Check/realme ]',
    1,
).replace(
    '\tmv /tmp/anykernel/LawRun-Kernel/kernel/Old/Image.gz-dtb $home;',
    '\tmv /tmp/anykernel/LawRun-Kernel/kernel/Old/Image.gz-dtb $home;\n'
    '\tmv /tmp/anykernel/LawRun-Kernel/kernel/Old/dtbo.img $home;',
    1,
)
open(p, "w").write(s.replace(old, new, 1))

os.makedirs("LawRun-Kernel/Check/apollo", exist_ok=True)

# 4. FinalInstallation.sh: flash the dtbo on the Magisk path as well
p2 = "LawRun-Kernel/Setup/FinalInstallation.sh"
s2 = open(p2).read()
old2 = (
    'if [ "$magisk_present" = true ]; then\n'
    '  write_boot;\n'
    'else\n'
    '  flash_boot;\n'
    '  flash_dtbo;\n'
    'fi'
)
new2 = (
    'if [ "$magisk_present" = true ]; then\n'
    '  write_boot;\n'
    '  flash_dtbo;\n'
    'else\n'
    '  flash_boot;\n'
    '  flash_dtbo;\n'
    'fi'
)
assert old2 in s2, "FinalInstallation.sh anchor not found"
open(p2, "w").write(s2.replace(old2, new2, 1))

print("apollo installer patch applied")
print("check/apollo present:", os.path.isdir("LawRun-Kernel/Check/apollo"))
print("dtbo.img in package:", os.path.exists("LawRun-Kernel/kernel/Old/dtbo.img"))
