cask "ocideck" do
  version "0.7.34"
  sha256 "2a69eb83cc12ba1b469a2ffd990f4f5d1d9d36c2e6607a5d95b783c8b00f0fba"

  url "https://pawprint.vigilis.online/LibreKAT/Ocideck/releases/download/v0.7.34/ocideck-macos-0.7.34.zip"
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
