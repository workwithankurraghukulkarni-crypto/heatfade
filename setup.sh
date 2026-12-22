#!/bin/bash
# GitHub Codespaces runs this once by itself. You can also run it:  bash setup.sh
# It installs the Python libraries and the fonts HeatFade uses.

pip3 install -r requirements.txt

mkdir -p ~/.fonts
cp fonts/*.otf fonts/*.ttf ~/.fonts/
fc-cache -f 2>/dev/null

echo "Setup is done. Now run: python app.py"
