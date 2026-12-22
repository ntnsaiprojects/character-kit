#!/bin/bash
# package.sh OUT_DIR [VOICE_ID]   -> OUT_DIR/make-character-reel.zip and SKILL.md, complete with the character files
set -e; cd "$(dirname "$0")"; O=$(realpath -m "$1"); V=$2; T=$(mktemp -d); D="$T/make-character-reel"; mkdir -p "$O" "$D/character/animation/heads" "$D/example"
cp -r SKILL.md engine scripts "$D/"; cp example/reel.json "$D/example/"; rm -rf "$D/scripts/__pycache__"
cp ../05_source/{base.jpg,rig.py,expressions.py} "$D/character/"; cp ../05_source/animation/{body2.py,cutout.py,heads.py,collar.png} "$D/character/animation/"
ffmpeg -v error -y -i ../01_expressions/_contact_sheet.png -vf "scale='min(1600,iw)':-2" -q:v 3 "$D/character/sheet_faces.jpg"; ffmpeg -v error -y -i ../03_body_poses_transparent/_poses_sheet.png -q:v 3 "$D/character/sheet_poses.jpg"
[ -z "$V" ] || sed -i "s/YOUR_VOICE_ID/$V/g" "$D/SKILL.md" "$D/example/reel.json"
python3 -c "import shutil,sys; shutil.make_archive(sys.argv[1] + '/make-character-reel', 'zip', sys.argv[2], 'make-character-reel')" "$O" "$T"
cp "$D/SKILL.md" "$O/SKILL.md"; rm -rf "$T"; ls -la "$O"
