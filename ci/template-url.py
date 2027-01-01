#!/usr/bin/env python3
"""Print the download URL of the LawRun-8250-05.0.zip installer template on Pling."""
import json
import urllib.request

d = json.load(urllib.request.urlopen("https://api.kde-look.org/ocs/v1/content/data/2046467?format=json"))["data"][0]
for i in range(1, 80):
    if d.get("downloadname%d" % i) == "LawRun-8250-05.0.zip":
        print(d["downloadlink%d" % i])
        break
else:
    raise SystemExit("template LawRun-8250-05.0.zip not found on the product")
