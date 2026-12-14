cask "ocideck" do
  version "0.7.30"
  sha256 "d1d1b0d2338bf92d7f4e0761a6a4b650c3bed9c09e66114c3a8685dd8b6cf04f"

  url "https://pawprint.vigilis.online/LibreKAT/Ocideck/releases/download/v0.7.30/ocideck-macos-0.7.30.zip"
  name "OciDeck"
  desc "Open-source presentation app for decks, notes, and collaborative sessions"
  homepage "https://ocideck.librekat.nl"

  depends_on macos: ">= :monterey"

  app "OciDeck.app"

  # Zonder deze regel vervangt `brew upgrade` de bundel terwijl de app
  # draait. Dat levert half vervangen frameworks op en een app die pas bij
  # de volgende start met een dyld-fout stukloopt.
  uninstall quit: "com.dewinter.ocideck"

  zap trash: [
    "~/Library/Application Support/com.dewinter.ocideck",
    "~/Library/Caches/com.dewinter.ocideck",
    "~/Library/Preferences/com.dewinter.ocideck.plist",
  ]
end
