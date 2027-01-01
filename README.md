<p align="center">
  <img src="custom_components/nimipaivat/brand/icon@2x.png" alt="Nimipäivät" width="128">
</p>

<h1 align="center">Nimipäivät</h1>

<p align="center">
🎂 Home Assistant -integraatio: tämän päivän ja huomisen nimipäivät, liputuspäivät ja juhlapäivät Helsingin yliopiston almanakkatoimiston virallisesta rajapinnasta.<br>
<em>Finnish name days, flag days and holidays from the official University of Helsinki Almanac Office API.</em>
</p>

<p align="center">
  <a href="https://github.com/PilcQ/ha-nimipaivat/actions/workflows/validate.yml"><img src="https://img.shields.io/github/actions/workflow/status/PilcQ/ha-nimipaivat/validate.yml?branch=main&label=Validate&logo=github" alt="Validate"></a>
  <a href="https://github.com/PilcQ/ha-nimipaivat/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/PilcQ/ha-nimipaivat/tests.yml?branch=main&label=Tests&logo=pytest" alt="Tests"></a>
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=PilcQ&repository=ha-nimipaivat&category=integration"><img src="https://img.shields.io/badge/Marketplace-Default-41BDF5.svg?logo=home-assistant" alt="Marketplace"></a>
  <a href="https://github.com/PilcQ/ha-nimipaivat/releases"><img src="https://img.shields.io/github/v/release/PilcQ/ha-nimipaivat?include_prereleases&label=release" alt="Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/PilcQ/ha-nimipaivat" alt="License"></a>
  <a href="https://www.home-assistant.io/"><img src="https://img.shields.io/badge/Home%20Assistant-2025.8%2B-41BDF5?logo=home-assistant" alt="Home Assistant"></a>
  <a href="https://analytics.home-assistant.io/custom_integrations.json"><img src="https://img.shields.io/badge/dynamic/json?color=41BDF5&logo=home-assistant&label=installations&cacheSeconds=15600&url=https://analytics.home-assistant.io/custom_integrations.json&query=$.nimipaivat.total" alt="Installations"></a>
  <a href="https://github.com/PilcQ/ha-nimipaivat/commits/main"><img src="https://img.shields.io/github/last-commit/PilcQ/ha-nimipaivat" alt="Last commit"></a>
  <a href="https://github.com/PilcQ/ha-nimipaivat/issues"><img src="https://img.shields.io/github/issues/PilcQ/ha-nimipaivat" alt="Issues"></a>
  <a href="https://github.com/PilcQ/ha-nimipaivat/stargazers"><img src="https://img.shields.io/github/stars/PilcQ/ha-nimipaivat?style=flat" alt="Stars"></a>
  <a href="https://www.buymeacoffee.com/pilcq"><img src="https://img.shields.io/badge/Buy%20me%20a%20coffee-pilcq-FFDD00?logo=buymeacoffee&logoColor=black" alt="Buy Me a Coffee"></a>
</p>

> [!IMPORTANT]
> Integraatio tarvitsee oman, henkilökohtaisen API-avaimen almanakkatoimiston nimipäivärajapintaan. Avain on maksuton pienelle käytölle (alle 100 käyttäjää). Jokainen Home Assistant -asennus käyttää omaa avaintaan, eikä avainta saa jakaa muille.

> 🌐 **Esittely kuvien kanssa:** [mitä integraatio tekee ja miten saat sen käyttöön](https://www.kulppalabs.fi/home-assistant/nimipaivat/) (Kulppa Labs)

## Mitä integraatio tekee

<p align="center"><img src="docs/images/nimipaiva-card.png" alt="Nimipäivä-kortti: suomalaiset, suomenruotsalaiset, koirien ja kissojen nimet omilla riveillään" width="400"></p>

| Ominaisuus | Tila |
|---|---|
| 🎂 Tämän päivän nimipäivät | ✅ |
| 📅 Huomisen nimipäivät | ✅ |
| 🗂️ Kalenterit: suomalainen, suomenruotsalainen, saamelainen, ortodoksinen, historialliset nimet sekä koirien, kissojen ja hevosten nimipäivät | ✅ |
| 🇫🇮 Liputuspäivä tänään | ✅ |
| 🎉 Juhlapäivä tänään (viralliset juhla- ja pyhäpäivät) | ✅ |
| 🃏 Oma dashboard-kortti, joka asentuu integraation mukana | ✅ |
| 🏷️ Kortissa jokainen kalenteri omalla rivillään pienen kuvakkeen kanssa | ✅ |
| 🔄 Päivitys heti keskiyön jälkeen | ✅ |
| 🔔 Valmiit automaatiopohjat: päivän nimipäivät, tutun nimipäivä ja liputuspäivä | ✅ |

## API-avaimen hankkiminen

1. Pyydä maksuton avain [Helsingin yliopiston almanakkatoimistolta](https://almanakka.helsinki.fi/en/name-days/name-day-interface). Kerro, että käytät sitä omassa Home Assistantissasi.
2. Saat avaimen sähköpostilla. Se alkaa `ndt_`.
3. Älä tallenna avainta julkisiin paikkoihin, kuten GitHubiin tai foorumiviesteihin.

Ilmainen taso riittää hyvin kotikäyttöön. Integraatio tekee noin 30 pyyntöä vuorokaudessa, kun raja on 100 pyyntöä tunnissa.

## Asennus

### Marketplace (suositeltu)

[![Avaa Home Assistantissa](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=PilcQ&repository=ha-nimipaivat&category=integration)

Nimipäivät löytyy Home Assistantin Marketplacesta. Se vaatii Home Assistant 2025.8:n tai uudemman.

1. Avaa **Asetukset → Marketplace** tai paina yllä olevaa painiketta.
2. Hae **Nimipäivät** ja asenna se.
3. Käynnistä Home Assistant uudelleen.

### Käsin

1. Lataa `nimipaivat.zip` [uusimmasta julkaisusta](https://github.com/PilcQ/ha-nimipaivat/releases/latest).
2. Pura se kansioon `config/custom_components/nimipaivat`.
3. Käynnistä Home Assistant uudelleen.

## Käyttöönotto

[![Lisää integraatio](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=nimipaivat)

**Asetukset → Laitteet ja palvelut → Lisää integraatio → Nimipäivät**

<p align="center"><img src="docs/images/config-flow.png" alt="Käyttöönoton asetukset" width="420"></p>

| Kenttä | Pakollinen | Selitys |
|---|---|---|
| API-avain | Kyllä | Henkilökohtainen avaimesi almanakkatoimiston rajapintaan, alkaa `ndt_`. Avain tarkistetaan heti. |
| Kalenterit | Vähintään yksi | Mitkä nimipäiväkalenterit näytetään. Oletuksena vain suomalainen. |

### Valittavat kalenterit

Voit valita yhden tai useamman kalenterin. Sensorin tilassa nimet ovat yhdessä listassa aina tässä järjestyksessä (riippumatta siitä, missä järjestyksessä valitsit kalenterit), ja sama nimi näytetään vain kerran. Jokaisen kalenterin nimet ovat lisäksi omassa attribuutissaan.

| Kalenteri (fi / en) | Attribuutti | Kortin kuvake | Esimerkki 6.12. |
|---|---|---|---|
| Suomalainen / Finnish | `suomi` | `mdi:account` | Niko, Niilo, Niklas, Niki, Niila, Nikolas, Nikolai |
| Suomenruotsalainen / Finland-Swedish | `ruotsi` | `mdi:account-outline` | Nils, Niklas, Nico, Nicole, Nicolas, Nicolina |
| Saamelainen / Sámi | `saame` | `mdi:account-circle-outline` | Niillas, Nigá, Nibá, … |
| Ortodoksinen / Orthodox | `ortod` | `mdi:church` | Klaus, Niila, Niilo, … |
| Historialliset nimet / Historical names | `historiallinen` | `mdi:book-open-variant` | Nikolaus |
| Koirat / Dogs | `koira` | `mdi:dog` | Nikke, Niksu |
| Kissat / Cats | `kissa` | `mdi:cat` | Nikke, Nisse, Niilo |
| Hevoset / Horses | `hevonen` | `mdi:horse` | Nicolas, Nixon, Ihmeniilo |

Vinkki: jos haluat esimerkiksi ihmisten ja lemmikkien nimipäivät eri paikkoihin, valitse kaikki tarvittavat kalenterit ja käytä kortissa tai automaatiossa attribuuttia, esim. `{{ state_attr('sensor.nimipaivat_nimipaivat_tanaan', 'koira') }}`.

### Myöhemmin muutettavat asetukset

| Mistä | Mitä voi muuttaa |
|---|---|
| **Asetukset** (⚙️) integraation kohdalla | Kalenterit ja niiden valinta |
| Valikko (⋮) → **Määritä uudelleen** | API-avain |
| Ilmoitus "Päivitä API-avain" | Tulee itsestään, jos rajapinta hylkää avaimen |

Kielen valinta ei ole erillinen asetus: liputus- ja juhlapäivien nimet tulevat ruotsiksi, jos Home Assistantin kieli on ruotsi, muuten suomeksi.

Asetusten muuttaminen ei muuta entiteettien nimiä eikä tunnuksia.

## Entiteetit

| Entiteetti | Tila | Attribuutit |
|---|---|---|
| `sensor.nimipaivat_nimipaivat_tanaan` | Nimet pilkulla eroteltuina, esim. `Aapo, Aappo, Rami` | `names` (lista), nimet kalentereittain (`suomi`, `ruotsi`, …), `date`, `holiday`, `flag_day`, `notable_day` |
| `sensor.nimipaivat_nimipaivat_huomenna` | Huomisen nimet | Samat kuin yllä |
| `binary_sensor.nimipaivat_liputuspaiva_tanaan` | `on` liputuspäivänä | `day_name`, `flags` (`fi`, `ax`) |
| `binary_sensor.nimipaivat_juhlapaiva_tanaan` | `on` virallisena juhla- tai pyhäpäivänä | `day_name` |

Entiteettien tunnukset riippuvat Home Assistantin kielestä. Jos päivälle ei ole nimiä (esim. joulupäivä), tila on `tuntematon`. Jos rajapinta ei vastaa, entiteetit ovat `ei saatavilla`.

## Dashboard-kortti

Kortti asentuu integraation mukana, eikä sitä tarvitse lisätä resursseihin. Lisää kojelaudalle **Lisää kortti → Nimipäivä card** tai YAML:lla:

```yaml
type: custom:nimipaiva-card
# display: icons                          # icons, labels, both tai list
# show_date: true                         # päivämäärä otsikossa
# title: Nimipäivät                       # otsikko, oletuksena käyttöliittymän kielellä
# today_entity: sensor.nimipaivat_nimipaivat_tanaan
# tomorrow_entity: sensor.nimipaivat_nimipaivat_huomenna
# flag_day_entity: binary_sensor.nimipaivat_liputuspaiva_tanaan
# holiday_entity: binary_sensor.nimipaivat_juhlapaiva_tanaan
```

| Kortin asetus | Oletus | Selitys |
|---|---|---|
| `display` | `icons` | Miten eri kalenterien nimet erotetaan, kun valittuna on useampi kalenteri: `icons` = oma rivi ja pieni harmaa kuvake (kalenterin nimi näkyy, kun osoitin on kuvakkeen päällä), `labels` = oma rivi ja kalenterin nimi tekstinä, `both` = kuvake ja teksti, `list` = kaikki nimet yhdessä listassa kuten ennen |
| `title` | Nimipäivät / Namnsdagar / Name days | Kortin otsikko |
| `show_date` | `true` | Näyttää tämän päivän päivämäärän otsikossa, esim. *Nimipäivät 20.12.2026*. Muoto tulee Home Assistant -profiilisi päivämäärämuodosta (**Profiili → Yleiset → Päivämäärän muoto**). `false` piilottaa päivämäärän. |
| `today_entity` | löydetään itse | Tämän päivän nimipäiväsensori |
| `tomorrow_entity` | löydetään itse | Huomisen nimipäiväsensori |
| `flag_day_entity` | löydetään itse | Liputuspäivän binäärisensori |
| `holiday_entity` | löydetään itse | Juhlapäivän binäärisensori |

Kun valittuna on useampi kalenteri, kortti näyttää jokaisen kalenterin nimet omalla rivillään. Rivi näytetään vain, jos kalenterissa on sinä päivänä nimiä. Kuvakkeet on lueteltu [kalenteritaulukossa](#valittavat-kalenterit).

<p align="center"><img src="docs/images/nimipaiva-card-calendars.png" alt="Kortti, jossa kaikki kalenterit on valittu" width="400"></p>

Kortti löytää integraation entiteetit itse. Otsikossa on tämän päivän päivämäärä. Kortti näyttää tämän päivän ja huomisen nimet sekä liputus- ja juhlapäivän, kun sellainen on. Teksti on suomeksi, ruotsiksi tai englanniksi käyttöliittymän kielen mukaan. Kuva kortista on [yllä](#mitä-integraatio-tekee).

## Valmiit automaatiot (blueprintit)

Kolme valmista automaatiopohjaa. Tuo pohja napista, valitse **Luo automaatio** ja täytä kentät. Ilmoitus lähetetään puhelimeen, jossa on Home Assistant -sovellus.

| Blueprint | Mitä se tekee | Asetukset | Tuo |
|---|---|---|---|
| **Päivän nimipäivät ilmoituksena** | Kertoo valittuna kellonaikana päivän nimipäivät ja halutessasi myös huomisen | Kellonaika, kalenterit (esim. vain ihmiset tai vain lemmikit), huomisen nimet mukaan, otsikko, laite | [![Tuo blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FPilcQ%2Fha-nimipaivat%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fnimipaivat%2Fdaily_name_days.yaml) |
| **Muistutus tutun nimipäivästä** | Muistuttaa, kun jollakin antamistasi nimistä on nimipäivä | Nimet pilkulla eroteltuina (esim. `Jukka, Maija, Musti`), muistutus nimipäivänä, edellisenä päivänä tai molempina, kellonaika, laite | [![Tuo blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FPilcQ%2Fha-nimipaivat%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fnimipaivat%2Fname_day_reminder.yaml) |
| **Liputuspäivän muistutus** | Muistuttaa aamulla, kun tänään liputetaan | Kellonaika, laite | [![Tuo blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FPilcQ%2Fha-nimipaivat%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fnimipaivat%2Fflag_day.yaml) |

Päivän nimipäivät -pohjassa valittujen kalenterien pitää olla valittuina myös integraation asetuksissa. Tutun nimipäivän muistutus etsii nimeä kaikista integraatiossa valituista kalentereista, eivätkä isot ja pienet kirjaimet haittaa.

Jos haluat ilmoituksen muualle kuin puhelimeen, tee automaatio itse [alla olevien esimerkkien](#esimerkkiautomaatio) pohjalta.

## Esimerkkiautomaatio

Ilmoitus aamulla, kenellä on nimipäivä:

```yaml
automation:
  - alias: Päivän nimipäivät
    triggers:
      - trigger: time
        at: "07:30:00"
    conditions:
      - condition: template
        value_template: "{{ states('sensor.nimipaivat_nimipaivat_tanaan') not in ['unknown', 'unavailable'] }}"
    actions:
      - action: notify.notify
        data:
          title: Nimipäivät tänään
          message: "{{ states('sensor.nimipaivat_nimipaivat_tanaan') }}"
```

Liputuspäivän muistutus:

```yaml
automation:
  - alias: Liputuspäivä
    triggers:
      - trigger: time
        at: "07:00:00"
    conditions:
      - condition: state
        entity_id: binary_sensor.nimipaivat_liputuspaiva_tanaan
        state: "on"
    actions:
      - action: notify.notify
        data:
          message: "Tänään liputetaan: {{ state_attr('binary_sensor.nimipaivat_liputuspaiva_tanaan', 'day_name') }}"
```

## Tietolähde ja lisenssi

Nimipäivä- ja kalenteritiedot: **Helsingin yliopiston almanakkatoimisto**, [Nimipäivä- ja kalenterirajapinta](https://almanakka.helsinki.fi/en/name-days/name-day-interface) ([dokumentaatio](https://docs.nimipaivarajapinta.fi/)).

> Calendar and name day data provided by the University of Helsinki Almanac Office.

Suomalaiset ja suomenruotsalaiset nimipäiväluettelot ovat Helsingin yliopiston tekijänoikeudellisesti suojaamia. Siksi integraatio **ei sisällä nimipäiväluetteloa**, vaan hakee rajapinnasta vain tämän päivän ja huomisen tiedot käyttäjän omalla avaimella. Lähdemaininta näkyy jokaisen entiteetin attribuutioissa ja kortissa.

Tiedot haetaan kuuden tunnin välein ja heti keskiyön jälkeen. Yksi päivitys tekee noin viisi hakua, jotka lähtevät yhtä aikaa, ja se keskeytyy viimeistään 45 sekunnissa, vaikka rajapinta ei vastaisi. Jos päivitys epäonnistuu, entiteetit ovat tilassa *ei käytettävissä* ja haku yritetään uudelleen 15 minuutin välein, kunnes se onnistuu. Home Assistant ei jää odottamaan rajapintaa.

## Vianetsintä

| Ongelma | Mitä tehdä |
|---|---|
| "API-avain hylättiin" | Tarkista avain. Jos se on vanhentunut, Home Assistant pyytää uutta avainta ilmoituksella. |
| "Rajapintaan ei saatu yhteyttä" | Yritä hetken päästä uudelleen. Home Assistant yrittää itse uudelleen. |
| Nimet näkyvät väärän päivän mukaan | Tarkista Home Assistantin aikavyöhyke (**Asetukset → Järjestelmä → Yleiset**). |
| Kortti ei näy | Päivitä selain tyhjentäen välimuisti (Ctrl+F5) tai käynnistä mobiilisovellus uudelleen. |

Virheilmoitukseen voi liittää diagnostiikan: integraatiomerkinnän valikko (⋮) → **Lataa diagnostiikka**. API-avain on poistettu siitä.

## Poistaminen

1. Poista Nimipäivä-kortit kojelaudoilta.
2. **Asetukset → Laitteet ja palvelut → Nimipäivät**: valikko (⋮) → **Poista**.
3. Poista integraatio Marketplacesta. Jos asensit sen käsin, poista kansio `config/custom_components/nimipaivat`.
4. Käynnistä Home Assistant uudelleen.

## In English

Nimipäivät shows today's and tomorrow's Finnish name days (Finnish, Finland-Swedish, Sámi, Orthodox, historical, and pet calendars), plus binary sensors for flag days and public holidays. Data comes from the official University of Helsinki Almanac Office API. **Each installation needs its own free API key**, which you request from the [Almanac Office](https://almanakka.helsinki.fi/en/name-days/name-day-interface). The name lists are copyrighted, so the integration bundles no list and fetches only today and tomorrow. Install it from the Home Assistant Marketplace (**Settings → Marketplace**, search for Nimipäivät; Home Assistant 2025.8 or newer), restart, then add it under **Settings → Devices & services → Add integration → Nimipäivät**. A dashboard card (`custom:nimipaiva-card`) is bundled with the integration, and three automation blueprints (daily name days, a reminder for chosen names, flag day) can be imported from the README.

## Kehitys

```bash
pip install -r requirements_test.txt
pytest
```

Testit käyttävät tallennettuja vastauksia, eivätkä ne tarvitse API-avainta.

## Tuki

Lisää integraatioita ja puhelinsovelluksia: [Kulppa Labs](https://www.kulppalabs.fi/home-assistant/).

Jos löydät virheen tai sinulla on idea, avaa [issue](https://github.com/PilcQ/ha-nimipaivat/issues). Jos integraatio on sinulle hyödyllinen, voit tarjota kahvit:

<a href="https://www.buymeacoffee.com/pilcq"><img src="https://img.shields.io/badge/Buy%20me%20a%20coffee-pilcq-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black" alt="Buy Me a Coffee"></a>

## Lisenssi

Koodi: [MIT](LICENSE). Nimipäivä- ja kalenteritiedot kuuluvat Helsingin yliopistolle, ja niiden käyttöön sovelletaan almanakkatoimiston ehtoja.
