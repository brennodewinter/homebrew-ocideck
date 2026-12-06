cask "ocideck" do
  version "0.7.25"
  sha256 "8086617a5b8a30d2c5e3552d5baaaf136f1624a1c3c56f679637d363e0cb1e21"

  url "https://pawprint.vigilis.online/LibreKAT/Ocideck/releases/download/v0.7.25/ocideck-macos-0.7.25.zip"
  name "OciDeck"
  desc "Open-source presentation app for decks, notes, and collaborative sessions"
  homepage "https://ocideck.librekat.nl"

  depends_on arch: :arm64

  app "OciDeck.app"

  # Zonder deze regel vervangt `brew upgrade` de bundel terwijl de app
  # draait. Dat levert half vervangen frameworks op en een app die pas bij
  # de volgende start met een dyld-fout stukloopt.
  uninstall quit: "com.dewinter.ocideck"
end
