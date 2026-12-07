#!/usr/bin/env bash
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BEPINEX_DIR="${1:-}"
if [[ -z "$BEPINEX_DIR" ]]; then
  echo "Usage: $0 /chemin/vers/VenusClub-Linux/BepInEx/core" >&2
  exit 2
fi
if [[ ! -f "$BEPINEX_DIR/BepInEx.dll" ]]; then
  echo "BepInEx.dll introuvable dans : $BEPINEX_DIR" >&2
  exit 2
fi
if ! command -v dotnet >/dev/null 2>&1; then
  echo "Le SDK .NET 8 est requis pour compiler le module." >&2
  exit 2
fi

OUT="$HERE/.build"
rm -rf "$OUT"
mkdir -p "$OUT/stub" "$OUT/plugin" "$OUT/planning-portraits" "$HERE/release"
dotnet build "$HERE/UnityCoreStub/UnityCoreStub.csproj" -c Release -o "$OUT/stub"
dotnet build "$HERE/VenusClubHealthAddon.csproj" -c Release -o "$OUT/plugin" \
  -p:BepInExDir="$BEPINEX_DIR" \
  -p:UnityCoreStubPath="$OUT/stub/UnityEngine.dll"
dotnet build "$HERE/PlanningPortraits/PlanningPortraits.csproj" -c Release -o "$OUT/planning-portraits" \
  -p:BepInExDir="$BEPINEX_DIR" \
  -p:UnityCoreStubPath="$OUT/stub/UnityEngine.dll"
cp "$OUT/plugin/VenusClubHealth.dll" "$HERE/release/VenusClubHealth.dll"
cp "$OUT/planning-portraits/VenusClubPlanningPortraits.dll" "$HERE/release/VenusClubPlanningPortraits.dll"
echo "Plugins prêts :"
echo "  $HERE/release/VenusClubHealth.dll"
echo "  $HERE/release/VenusClubPlanningPortraits.dll"
