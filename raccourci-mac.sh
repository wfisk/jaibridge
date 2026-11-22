#!/bin/sh
# Crée l'application « Je bridge » dans Applications et son lien sur le Bureau, puis propose de l'ajouter
# au Dock (--dock : sans demander). À relancer si le projet change de dossier.
# --remplacer (src/raccourcis.py, au lancement de la 2.0) : à la place de « Bridge Coach.app » des versions 1.x,
# sans rien demander ; la nouvelle prend sa place dans le Dock ; l'ancienne est retirée dès qu'elle ne tourne plus.
# Une petite application AppleScript : un script shell dans un .app n'a pas le droit de lire Documents,
# et macOS ne lui demande rien.
set -e
ICI="$(cd "$(dirname "$0")" && pwd)"
APP="/Applications/Je bridge.app"
VIEILLE="/Applications/Bridge Coach.app"
creer() {
rm -rf "$APP"
# elle reste ouverte tant que le programme tourne : sinon macOS le signale comme tâche de fond ; un clic
# sur son icône remet la fenêtre devant. Le processus de la fenêtre se retire du Dock (src/app.py).
SCRIPT="$(mktemp)"
cat > "$SCRIPT" <<FIN
on run
	do shell script quoted form of "$ICI/bridge-coach.sh" & " > /dev/null 2>&1 &"
end run

on reopen
	do shell script "/usr/bin/curl -s -m 2 http://localhost:8123/devant > /dev/null 2>&1 || true"
end reopen

property demarre : false

on idle
	if not demarre then
		set demarre to true
		return 20
	end if
	try
		do shell script "/usr/bin/pgrep -f " & quoted form of "$ICI/src/app.py"
	on error
		quit
	end try
	return 5
end idle
FIN
osacompile -s -o "$APP" "$SCRIPT"
rm -f "$SCRIPT"
# l'icône de l'applet est aussi dans Assets.car, qui passe avant applet.icns : on le retire
rm -f "$APP/Contents/Resources/Assets.car"
/usr/libexec/PlistBuddy -c "Delete :CFBundleIconName" "$APP/Contents/Info.plist" 2>/dev/null || true
cp "$ICI/src/icone.icns" "$APP/Contents/Resources/applet.icns"
plutil -replace NSDocumentsFolderUsageDescription -string "Vos séances et vos rapports sont dans le dossier Documents." "$APP/Contents/Info.plist"
codesign --force --deep --sign - "$APP"
ln -sfn "$APP" "$HOME/Desktop/Je bridge"
touch "$APP"
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$APP"
echo "Créée : $APP, avec son lien sur le Bureau."
}

# le Dock : seulement si l'utilisateur le veut, et une seule fois
dans_le_dock() { defaults read com.apple.dock persistent-apps 2>/dev/null | grep -q "${1:-Je%20bridge.app}"; }
ajouter_dock() {
    if dans_le_dock; then echo "Je bridge est déjà dans le Dock."; return; fi
    defaults write com.apple.dock persistent-apps -array-add "<dict><key>tile-data</key><dict><key>file-data</key><dict>\
<key>_CFURLString</key><string>file:///Applications/Je%20bridge.app/</string>\
<key>_CFURLStringType</key><integer>15</integer></dict></dict></dict>"
    killall Dock
    echo "Je bridge est ajouté au Dock."
}
# l'icône de Bridge Coach dans le Dock devient celle de Je bridge, à la même place (Python : celui du programme)
remplacer_dock() {
    dans_le_dock "Bridge%20Coach.app" || return 0
    PY="$ICI/.venv/bin/python"; [ -x "$PY" ] || return 0
    defaults export com.apple.dock - | "$PY" -I -c '
import plistlib, sys
p = plistlib.loads(sys.stdin.buffer.read())
for t in p.get("persistent-apps", []):
    d = t.get("tile-data", {}); f = d.get("file-data", {})
    if "Bridge%20Coach.app" in f.get("_CFURLString", ""):
        f["_CFURLString"] = f["_CFURLString"].replace("Bridge%20Coach.app", "Je%20bridge.app")
        d.pop("book", None); d["file-label"] = "Je bridge"
sys.stdout.buffer.write(plistlib.dumps(p))' | defaults import com.apple.dock -
    killall Dock
    echo "Le Dock montre Je bridge à la place de Bridge Coach."
}

if [ "${1:-}" = "--remplacer" ]; then
    [ -d "$APP" ] || creer                                 # déjà créée (elle a peut-être ouvert le programme) : gardée
    remplacer_dock
    [ -L "$HOME/Desktop/Bridge Coach" ] && rm -f "$HOME/Desktop/Bridge Coach"
    if [ -d "$VIEILLE" ] && ! pgrep -f "$VIEILLE" > /dev/null; then rm -rf "$VIEILLE"; echo "Retirée : $VIEILLE"; fi
    exit 0
fi
creer
if [ "${1:-}" = "--dock" ]; then
    ajouter_dock
elif [ -t 0 ] && ! dans_le_dock; then
    printf "Ajouter aussi Je bridge au Dock ? [o/N] "
    read reponse || reponse=""
    case "$reponse" in o|O|oui|Oui|OUI) ajouter_dock ;; *) echo "Pour le Dock plus tard : ./raccourci-mac.sh --dock, ou glisser l'application depuis Applications." ;; esac
fi
