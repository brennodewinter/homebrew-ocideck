cask "ocideck" do
  version "0.7.21"
  sha256 "80d2a7cb47b27db35dbc7dc32c7f359a5fefd3179cb6507fc14f5bed22afc9c7"

  url "https://pawprint.vigilis.online/LibreKAT/Ocideck/releases/download/v0.7.21/ocideck-macos-0.7.21.zip"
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
