cask "ocideck" do
  version "0.7.32"
  sha256 "133498fa96109a3b721fd35b46543afb27d3f0d3c742746e7c4ed0aeb789bc82"

  url "https://pawprint.vigilis.online/LibreKAT/Ocideck/releases/download/v0.7.32/ocideck-macos-0.7.32.zip"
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
