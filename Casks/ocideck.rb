cask "ocideck" do
  version "0.7.29"
  sha256 "301d106256c27ddf55414a34e025e411a34d085b567bd287a67da407559ea7bd"

  url "https://pawprint.vigilis.online/LibreKAT/Ocideck/releases/download/v0.7.29/ocideck-macos-0.7.29.zip"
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
