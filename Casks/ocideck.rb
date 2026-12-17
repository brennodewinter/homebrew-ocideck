cask "ocideck" do
  version "0.7.33"
  sha256 "6f00ac2996cfecfee2595482da4a521016c99dc0224b1eb52fa5fad199a3d55f"

  url "https://pawprint.vigilis.online/LibreKAT/Ocideck/releases/download/v0.7.33/ocideck-macos-0.7.33.zip"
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
