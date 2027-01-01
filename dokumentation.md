---
title: Dokumentation til Før og efter-værksted
---

# Dokumentation til Før og efter-værksted

[Åbn Før og efter-værksted](index.html)

Appen er én fil, `index.html`, som åbnes i en browser og virker offline. Billeder fra computeren bliver ikke sendt til en server. Kun billeder fra en URL kræver net.

## Sådan bruges den
1. Vælg "Interaktiv" til artikler eller "GIF" til sociale medier.
2. Vælg et førbillede og et efterbillede, træk dem ind, indsæt dem fra udklipsholderen, eller hent dem fra en URL.
3. Skriv mærkat, fotokredit og alternativ tekst.
4. Passer motiverne ikke sammen, så tryk "Læg oven på hinanden", og træk billedet på plads.
5. Vælg "Kopiér embed-kode" eller "Gem GIF".

Det seneste arbejde bliver gemt i browseren på den computer, du bruger. "Ny skyder" sletter det, også billederne, og kan ikke fortrydes.

## Billeder
- Billeder fra computeren skaleres til højst 1.600 pixel på den længste led. Skjulte oplysninger som GPS-position bliver fjernet.
- Billeder må gerne have forskelligt format. De bliver beskåret og aldrig strakt.
- Det, du skærer fra et billede fra computeren, kommer ikke med i embed-koden, men ligger stadig i projektfilen.
- Billeder i formatet HEIC fra iPhone virker ikke i alle browsere. Gem dem som JPG.

### Fra en URL
- Adressen skal begynde med `https://` og pege direkte på billedet. Delingslinks fra Dropbox og Google Drive laves om til billedlinks, men læg helst billedet i CMS'et, før artiklen udgives.
- Billedet skal blive liggende på samme adresse. Ellers forsvinder det også i artiklen.
- Hele originalen kan stadig ses på adressen, også det, du har skåret fra.
- Nogle servere lader ikke appen læse billedet. Så virker det i embed-koden, men ikke i PNG og GIF.

## Mærkater og fotokredit
I den vandrette visning kan du vælge mærkaternes plads. I den lodrette står førbilledets mærkat øverst i midten og efterbilledets nederst i midten. Fotokreditten står som standard nederst på billedet i den vandrette visning og ved siden af mærkaten i den lodrette. Fotokredit på billedet bliver skjult sammen med billedet, når skyderen trækkes helt til den ene side. Vælg "Under billedet", hvis begge fotografer altid skal kunne ses.

## Håndtaget
Håndtaget har fra start en tynd sort kant. Under "Ring om håndtaget" kan du vælge en farvet ring. Læsere, der styrer med tastaturet, får altid en tydelig markering om håndtaget.

## Embed-koder
| Type | Brug |
|---|---|
| Iframe med skyderen i koden | Standard. Alt ligger i koden. CMS'et skal tillade iframes med scripts |
| Iframe med link til `embed.html` | Kort kode. Kræver, at `embed.html` ligger på serveren, og at begge billeder er hentet fra en URL. Adressen kan også bruges som delingslink |
| Uden scripts, med faste trin | Læseren vælger mellem fem positioner og kan ikke trække. Til CMS'er, der blokerer scripts |

Er koden for lang til CMS'et, så læg billederne i CMS'et, og hent dem fra deres URL.

Læseren kan også styre skyderen med piletasterne, Page Up, Page Down, Home og End.

## GIF
- Billedet er højst 640 pixel på den længste led. Teksten lægges oveni.
- GIF'en viser førbilledet, glider til efterbilledet og tilbage igen uden at stoppe.
- Du kan ændre farten og pausen på hvert billede. Overskrift, forklaring, kilde og kredit kan komme med.
- En GIF har højst 256 farver, så fotos kan se lidt grovere ud end i den interaktive udgave.

## På serveren
Læg `index.html` og `embed.html` i samme mappe. Skal mappen hedde noget andet end `/SJ/beforeafter/`, så ret `MAPPE` øverst i scriptet. Erstat altid begge filer, når der kommer en ny version.

## Ret i koden
`VERSION`, `KREDIT`, `MAPPE` og `FMAX` står øverst i scriptet. Koden mellem `KERNE BEGYND` og `KERNE SLUT` skal være ens i `index.html` og `embed.html`. Testen kontrollerer det.

## Test
`python3 tests/test.py` kræver Python-pakkerne `playwright` og `pillow` samt Chrome.
