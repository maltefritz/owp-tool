~~~~~~~~~~~~~~~~
Quartierskonzept
~~~~~~~~~~~~~~~~

Dieses Anwendungsbeispiel zeigt, wie mit dem *owp-tool* die Ergebnisse eines
realen Planungsdokuments nachgerechnet werden können. Grundlage ist der
Abschlussbericht zum integrierten energetischen Quartierskonzept (EQK)
Steinbergkirche :cite:p:`EQKSteinbergkirche2025`, der im 6. Workshop als Praxisbeispiel bearbeitet wurde. Im
Bericht werden mehrere Varianten für ein Wärmenetz im Ortskern von
Steinbergkirche untersucht. Drei davon werden in diesem Tutorial mit dem Tool
abgebildet und mit den Ergebnissen des Berichts verglichen.

Im Mittelpunkt stehen zwei Fragenschwerpunkte:

* Wie ist die Herangehensweise für die Benutzung des Tools und welche
  Herausforderungen ergeben sich im Umgang mit realen Anwendungsfällen?
* Wie gut und in welcher Form lassen sich reale Ergebnisse reproduzieren und
  kann durch das Arbeiten mit dem Tool das Verständnis für die Planung erhöht
  werden?

Zunächst werden die Angaben aus dem Bericht beschrieben. Die Zwischenfragen
aus dem Workshop helfen dabei, die Angaben in Eingaben für das Tool zu
übersetzen. Alle Eingaben sind anschließend in einem ausklappbaren Abschnitt
zusammengefasst, sodass die eigene Umsetzung damit abgeglichen werden kann.
Falls eine allgemeine Einführung in die Bedienung des Tools benötigt wird, ist
diese im Tutorial :doc:`/Erste_Schritte/Erstes_Energiesystem` zu finden.

Aufgabenstellung
================

Für den Ortskern von Steinbergkirche wurde im Quartierskonzept ein Wärmenetz
mit einer Trassenlänge von 8.586 m geplant. Bei einer angenommenen
Anschlussquote von 70 % ergibt sich ein Gesamtwärmebedarf von 8.354 MWh pro
Jahr, der bereits den Trinkwarmwasserbedarf und die Wärmeverluste des Netzes
enthält. Ein stündliches Lastprofil für Steinbergkirche liegt nicht vor.

.. admonition:: Zwischenfragen Wärme

   * Welche Art von Daten ist zu verwenden?

Für das Wärmenetz werden Investitionskosten von ca. 5,15 Mio. € und für die
Hausanschlüsse von ca. 2,60 Mio. € angegeben. Die jährlichen Wartungskosten
betragen ca. 6.700 € für das Netz und ca. 63.600 € für die Hausanschlüsse.
Alle Investitionen werden mit 40 % über die Bundesförderung für effiziente
Wärmenetze (BEW) gefördert.

.. admonition:: Zwischenfragen Netz

   * Welche Kalkulationsmethode des Wärmenetzes ist sinnvoll?
   * Liegen Informationen über Trassenlänge und spezifische Kosten oder über
     die Gesamtkosten vor?

Alle Varianten des Berichts nutzen als Hauptwärmequelle die Wärme der
Biogas-BHKW zweier Biogasanlagen in der Nähe des Ortskerns. Die Wärme wird
von den Anlagenbetreibern zu einem Wärmepreis von 8 ct/kWh bezogen und ist
auf 6.000 MWh pro Jahr begrenzt. Ergänzt wird sie je nach Variante durch
weitere Wärmeerzeuger und einen Wärmespeicher.

**Variante 1: Erweiterung Biogasanlagen und Erdwärmesonden**

Erdwärmesonden in 100 bis 200 m Tiefe nutzen die Wärme aus dem Erdreich.
Eine Sole-Wärmepumpe hebt diese Wärme auf die Vorlauftemperatur des Netzes
von 65 °C und stellt eine konstante Grundversorgung sicher. Die Biogas-BHKW
liefern zusätzlich Wärme, insbesondere in Zeiten erhöhten Bedarfs. Ein
kleiner Wärmespeicher gleicht kurzfristige Schwankungen aus.

.. figure:: /_static/images/anwendungsbeispiel_quartierskonzept/schema_variante1.svg
   :alt: Schema von Variante 1 mit Erdwärmesonden, Sole-Wärmepumpe, Biogasanlagen und Biogas-BHKW, die über einen Wärmespeicher das Wärmenetz Steinbergkirche versorgen.
   :width: 100%
   :align: center

   Variante 1: Biogas-BHKW, Erdwärmesonden mit Sole-Wärmepumpe und
   Wärmespeicher (eigene Darstellung nach SO Ingenieure
   :cite:p:`EQKSteinbergkirche2025`).

**Variante 2: Erweiterung Biogasanlagen, Solarthermie und Großwärmespeicher**

Eine Solarthermieanlage liefert emissionsfreie Wärme, die direkt in das Netz
oder in einen Großwärmespeicher eingespeist wird. Im Winter und in den
Übergangszeiten übernehmen die Biogas-BHKW und eine Luft-Wärmepumpe die
Versorgung. Der Großwärmespeicher nimmt Wärmeüberschüsse aus sonnigen Tagen
oder aus den BHKW auf und gibt sie bei Bedarf an das Netz ab. Für die
Luft-Wärmepumpe nennt der Bericht in dieser Variante allerdings weder eine
Leistung noch Kosten oder eine Wärmeerzeugung.

.. figure:: /_static/images/anwendungsbeispiel_quartierskonzept/schema_variante2.svg
   :alt: Schema von Variante 2 mit Solarthermie, Luft-Wärmepumpe und Biogas-BHKW, die über einen Großwärmespeicher das Wärmenetz Steinbergkirche versorgen.
   :width: 100%
   :align: center

   Variante 2: Biogas-BHKW, Solarthermie, Luft-Wärmepumpe und
   Großwärmespeicher (eigene Darstellung nach SO Ingenieure
   :cite:p:`EQKSteinbergkirche2025`).

**Variante 3: Erweiterung Biogasanlagen und Luft-Wärmepumpe**

Eine Groß-Wärmepumpe nutzt die Umgebungsluft als Wärmequelle und hebt die
Wärme auf 65 °C. Sie ergänzt die Versorgung insbesondere in Phasen mit
geringem Bedarf. Die Biogas-BHKW übernehmen die Grundlast und decken die
Spitzenlasten. Wie in Variante 1 gleicht ein kleiner Wärmespeicher
kurzfristige Schwankungen aus.

.. figure:: /_static/images/anwendungsbeispiel_quartierskonzept/schema_variante3.svg
   :alt: Schema von Variante 3 mit Luft-Wärmepumpe, Biogasanlagen und Biogas-BHKW, die über einen Wärmespeicher das Wärmenetz Steinbergkirche versorgen.
   :width: 100%
   :align: center

   Variante 3: Biogas-BHKW, Luft-Wärmepumpe und Wärmespeicher (eigene
   Darstellung nach SO Ingenieure :cite:p:`EQKSteinbergkirche2025`).

.. admonition:: Zwischenfragen System

   * In welcher Form sind Anlagen abzubilden, die nicht als Standard im Tool
     vorhanden sind?

Die Biogas-BHKW haben eine Nennwärmeleistung von 2.611 kW in Variante 1,
2.880 kW in Variante 2 und 2.676 kW in Variante 3. Die Sole-Wärmepumpe hat
eine Nennleistung von 261 kW und eine Jahresarbeitszahl (JAZ) von 2,8. Ihre
Investitionskosten betragen inklusive Erdwärmesonden 487.800 €. Die
Solarthermieanlage hat eine Kollektorfläche von 10.000 m², einen Ertrag von
325 kWh/m² und Investitionskosten von 2.095.000 €. Die Luft-Wärmepumpe hat
eine Nennwärmeleistung von 464 kW, eine JAZ von 2,3 und Investitionskosten
von 696.000 €. Der Wärmespeicher hat in den Varianten 1 und 3 eine Kapazität
von 2.323 kWh bei Investitionskosten von 50.017 €, in Variante 2 eine
Kapazität von 15.706 kWh bei Investitionskosten von 338.167 €. Auch für die
Anlagen wird eine Förderung von 40 % über die BEW angenommen.

.. admonition:: Zwischenfragen Anlagen

   * Soll neben dem Einsatz auch die Kapazität der Anlagen optimiert werden?
   * In welcher Form sind Förderungen zu berücksichtigen?

Für den Strombezug der Wärmepumpen wird im Bericht ein konstanter Strompreis
von 24 ct/kWh angesetzt. Weitere Angaben zu Strompreisbestandteilen oder
Emissionsfaktoren werden nicht gemacht. Für die wirtschaftliche Bewertung
gelten ein Betrachtungshorizont von 20 Jahren und ein Zinssatz von 5 %.

.. dropdown:: Eingangsdaten

   .. rubric:: Wärme

   .. list-table:: Eingangsdaten Wärme
      :header-rows: 1
      :widths: 55 45

      * - Parameter
        - Wert
      * - Wärmelastdaten
        - Flensburg
      * - Betrachtungszeitraum
        - 2024
      * - Zeitraum
        - Ganzes Jahr
      * - Daten skalieren
        - Gesamtlast
      * - Gesamtlast
        - 8.354 MWh
      * - Wärmeerlös
        - Standardwert

   .. important::

      Für Steinbergkirche liegt kein stündliches Lastprofil vor. Deshalb wird
      das Profil von Flensburg verwendet und auf den Gesamtwärmebedarf aus
      dem Bericht skaliert. Die Spitzenlast beträgt damit ca. 2,47 MW. Der
      Wärmeerlös beeinflusst weder die Optimierung noch die
      Wärmegestehungskosten und bleibt deshalb auf dem Standardwert.

   .. rubric:: Netz

   Der Bericht nennt Gesamtkosten, das Tool erwartet bei der
   Kalkulationsmethode Spezifische Kosten aber Werte je Meter Trasse. Zudem
   kennt das Tool keine Förderung für das Netz. Die Kosten werden deshalb nach
   Abzug der BEW-Förderung auf die Trassenlänge umgerechnet. Um den Einfluss
   der Hausanschlüsse zu zeigen, werden zwei Netzvarianten betrachtet:

   .. list-table:: Eingangsdaten Netz
      :header-rows: 1
      :widths: 46 27 27

      * - Parameter
        - a) nur Wärmenetz
        - b) Wärmenetz und Hausanschlüsse
      * - Kalkulationsmethode
        - Spezifische Kosten
        - Spezifische Kosten
      * - Trassenlänge
        - 8,586 km
        - 8,586 km
      * - Spezifische Investitionskosten
        - 360 €/m
        - 541,4 €/m
      * - Spezifische fixe Netzkosten
        - 0,78 €/m
        - 8,19 €/m
      * - Spezifische variable Netzkosten
        - 0 €/MWh
        - 0 €/MWh

   .. important::

      Die Netzkosten beeinflussen die Optimierung nicht. Beide Netzvarianten
      führen deshalb zum gleichen Anlageneinsatz und unterscheiden sich nur in
      den Wärmegestehungskosten inklusive Netz. Es reicht daher aus, die
      Simulationen mit einer Netzvariante durchzuführen und die zweite
      Variante anschließend nur für die Kostenberechnung einzutragen.

   .. rubric:: System

   .. list-table:: Abbildung des Anlagenparks
      :header-rows: 1
      :widths: 34 30 12 12 12

      * - Reale Anlage
        - Komponente im Tool
        - V1
        - V2
        - V3
      * - Wärmebezug Biogas-BHKW
        - Externe Wärmequelle 1
        - x
        - x
        - x
      * - Sole-Wärmepumpe
        - Wärmepumpe 1
        - x
        -
        -
      * - Solarthermieanlage
        - Solarthermie 1
        -
        - x
        -
      * - Luft-Wärmepumpe
        - Wärmepumpe 1
        -
        -
        - x
      * - Wärmespeicher
        - Wärmespeicher 1
        - x
        - x
        - x

   .. important::

      Einige Vereinfachungen sind für die spätere Interpretation wichtig:

      * Die Biogas-BHKW werden nicht als Blockheizkraftwerk, sondern als
        externe Wärmequelle abgebildet. Die Wärme wird zum Wärmepreis
        eingekauft. Brennstoff, Stromerlöse und Emissionen der Biogasanlagen
        werden dadurch nicht berücksichtigt.
      * Die Begrenzung des Wärmebezugs auf 6.000 MWh pro Jahr kann im Tool
        nicht eingegeben werden. Es lässt sich nur die Leistung der
        Wärmequelle begrenzen.
      * Die Wärmepumpen werden mit einem konstanten COP abgebildet. Dafür
        wird die JAZ aus dem Bericht verwendet. Die Wärmequelle (Erdreich
        oder Luft) wird nicht gesondert modelliert.

   .. rubric:: Anlagen

   Um die Ergebnisse des Berichts nachzurechnen, werden die Kapazitäten aus
   dem Bericht fest vorgegeben. Optimiert wird nur der Anlageneinsatz. Die
   Investitionskosten werden auf die Leistung bzw. Fläche umgerechnet. Alle
   nicht genannten Parameter bleiben auf den Standardwerten.

   .. list-table:: Parameter Variante 1
      :header-rows: 1
      :widths: 30 40 30

      * - Anlage
        - Parameter
        - Wert
      * - Externe Wärmequelle 1
        - Installierte Leistung
        - 2,611 MW
      * - (Biogas-BHKW)
        - Spezifische Investitionskosten
        - 0 €/MW
      * -
        - Variable Betriebskosten
        - 80 €/MWh
      * - Wärmepumpe 1
        - Installierte Leistung
        - 0,261 MW
      * - (Sole-WP)
        - COP
        - 2,8
      * -
        - Spezifische Investitionskosten
        - 1.868.966 €/MW
      * -
        - Rel. Investitionskostenförderung
        - 40 %
      * - Wärmespeicher 1
        - Installierte Speicherkapazität
        - 2,323 MWh
      * -
        - Verhältnis Be- bzw. Entladeleistung zur Kapazität
        - 0,25
      * -
        - Spezifische Investitionskosten
        - 21.531 €/MWh
      * -
        - Rel. Investitionskostenförderung
        - 40 %
      * -
        - Ausgeglichener Speicher über Betrachtungsperiode
        - aktiviert
      * -
        - Initialspeicherstand
        - 50 %

   .. list-table:: Parameter Variante 2
      :header-rows: 1
      :widths: 30 40 30

      * - Anlage
        - Parameter
        - Wert
      * - Externe Wärmequelle 1
        - Installierte Leistung
        - 2,880 MW
      * - (Biogas-BHKW)
        - Spezifische Investitionskosten
        - 0 €/MW
      * -
        - Variable Betriebskosten
        - 80 €/MWh
      * - Solarthermie 1
        - Installierte Kollektorfläche
        - 10.000 m²
      * -
        - Kollektorwirkungsgrad
        - 27,2 %
      * -
        - Spezifische Investitionskosten
        - 209,5 €/m²
      * -
        - Rel. Investitionskostenförderung
        - 40 %
      * - Wärmespeicher 1
        - Installierte Speicherkapazität
        - 15,706 MWh
      * -
        - Verhältnis Be- bzw. Entladeleistung zur Kapazität
        - 0,25
      * -
        - Spezifische Investitionskosten
        - 21.531 €/MWh
      * -
        - Rel. Investitionskostenförderung
        - 40 %
      * -
        - Ausgeglichener Speicher über Betrachtungsperiode
        - aktiviert
      * -
        - Initialspeicherstand
        - 50 %

   .. list-table:: Parameter Variante 3
      :header-rows: 1
      :widths: 30 40 30

      * - Anlage
        - Parameter
        - Wert
      * - Externe Wärmequelle 1
        - Installierte Leistung
        - 2,676 MW
      * - (Biogas-BHKW)
        - Spezifische Investitionskosten
        - 0 €/MW
      * -
        - Variable Betriebskosten
        - 80 €/MWh
      * - Wärmepumpe 1
        - Installierte Leistung
        - 0,464 MW
      * - (Luft-WP)
        - COP
        - 2,3
      * -
        - Spezifische Investitionskosten
        - 1.500.000 €/MW
      * -
        - Rel. Investitionskostenförderung
        - 40 %
      * - Wärmespeicher 1
        - Installierte Speicherkapazität
        - 2,323 MWh
      * -
        - Verhältnis Be- bzw. Entladeleistung zur Kapazität
        - 0,25
      * -
        - Spezifische Investitionskosten
        - 21.531 €/MWh
      * -
        - Rel. Investitionskostenförderung
        - 40 %
      * -
        - Ausgeglichener Speicher über Betrachtungsperiode
        - aktiviert
      * -
        - Initialspeicherstand
        - 50 %

   .. important::

      Der Kollektorwirkungsgrad von 27,2 % ist so gewählt, dass die
      Solarthermie mit den Einstrahlungsdaten von Schleswig 2024 den im
      Bericht angegebenen Ertrag von 325 kWh/m² erreicht. Der Bericht enthält
      keine Angaben zur Be- und Entladeleistung des Speichers. Mit dem
      angenommenen Verhältnis von 0,25 kann der Speicher in vier Stunden
      vollständig be- oder entladen werden.

   .. rubric:: Versorgung

   .. list-table:: Eingangsdaten Versorgung
      :header-rows: 1
      :widths: 55 45

      * - Parameter
        - Wert
      * - Einstrahlungsort
        - Schleswig
      * - Jahr der Einstrahlung
        - 2024
      * - Strompreisvariante
        - konstant
      * - Strompreis
        - 240 €/MWh
      * - Berücksichtigung Strompreisbestandteile
        - nein
      * - Emissionsbilanzierung Strom
        - variabel
      * - Jahr der Emissionsdaten
        - 2024

   .. important::

      Der Strompreis von 24 ct/kWh aus dem Bericht ist ein Endkundenpreis.
      Die Strompreisbestandteile werden deshalb nicht zusätzlich
      berücksichtigt, da sie sonst doppelt in die Kosten eingehen würden.
      Schleswig ist der nächstgelegene Einstrahlungsort zu Steinbergkirche.
      Alle Zeitreihen stammen aus dem Jahr 2024 und passen damit zueinander.

   .. rubric:: Sonstiges

   Im Reiter Sonstiges werden die Standardwerte übernommen. Diese entsprechen
   den Annahmen des Berichts mit einem Kapitalzins von 5 % und einer
   Betrachtungsdauer von 20 Jahren. Als Solver wird ``HiGHS`` mit einem MIP
   Gap von 2 % verwendet.

Simulationen
============

.. admonition:: Aufgabe

   Bilde die Variante 1 bis 3 des Berichts ab, führe die Simulationen durch und
   beantworte folgende Fragen:

   * Wie werden die Anlagen eingesetzt und wie unterscheidet sich der Einsatz
     vom Bericht?
   * Wie sind die ökonomischen und ökologischen Ergebnisse im Vergleich zum
     Bericht einzuordnen?

Variante 1: Biogas und Sole-Wärmepumpe
--------------------------------------

.. dropdown:: Ergebnisse

   Das Versorgungssystem besteht aus den Biogas-BHKW als externer
   Wärmequelle, der Sole-Wärmepumpe und dem Wärmespeicher. Die Wärmepumpe
   bezieht ihren Strom aus dem Netz.

   .. figure:: /_static/images/anwendungsbeispiel_quartierskonzept/topologie_variante1.svg
      :alt: Versorgungssystem von Variante 1 im OWP-Tool mit externer Wärmequelle, Wärmepumpe und thermischem Speicher.
      :width: 50%
      :align: center

      Versorgungssystem von Variante 1 im OWP-Tool.

   Da keine Kapazität optimiert wird, entsprechen die Kapazitäten den
   Eingaben aus dem Bericht.

   .. list-table:: Kapazitäten Variante 1
      :header-rows: 1
      :widths: 60 40

      * - Anlage
        - Kapazität
      * - Externe Wärmequelle 1 (Biogas-BHKW)
        - 2,611 MW
      * - Wärmepumpe 1 (Sole-Wärmepumpe)
        - 0,261 MW
      * - Wärmespeicher 1
        - 2,323 MWh

   .. figure:: /_static/images/anwendungsbeispiel_quartierskonzept/waermeproduktion_variante1.svg
      :alt: Gesamtwärmebereitstellung je Anlage in Variante 1.
      :width: 100%
      :align: center

      Gesamtwärmebereitstellung je Anlage in Variante 1.

   Der gesamte Wärmebedarf von 8.354 MWh wird über die externe Wärmequelle
   gedeckt. Die Sole-Wärmepumpe wird nicht eingesetzt. Der Wärmespeicher
   wird mit ca. 1 MWh im Jahr praktisch nicht genutzt.

   .. list-table:: Ökonomische und ökologische Parameter Variante 1
      :header-rows: 1
      :widths: 60 40

      * - Kennzahl
        - Wert
      * - Investitionskosten Anlagen
        - 322.690 €
      * - Investitionskosten Wärmenetz (a / b)
        - 3.090.960 € / 4.648.460 €
      * - Betriebskosten Anlagen
        - 669.371 €/a
      * - Wärmegestehungskosten ohne Netz
        - 83,2 €/MWh
      * - Wärmegestehungskosten inkl. Netz (a / b)
        - 113,7 €/MWh / 136,3 €/MWh
      * - CO₂-Emissionen
        - 0 t/a

   Die variablen Betriebskosten entstehen vollständig durch den Wärmebezug
   aus den Biogas-BHKW. Die Investitionskosten der Anlagen gehen auf die
   Sole-Wärmepumpe und den Wärmespeicher zurück.

.. dropdown:: Vergleich mit dem Bericht

   .. list-table:: Vergleich Variante 1
      :header-rows: 1
      :widths: 46 27 27

      * - Kennzahl
        - Bericht
        - OWP-Tool
      * - Wärme Biogas-BHKW
        - 6.000 MWh (72 %)
        - 8.354 MWh (100 %)
      * - Wärme Sole-Wärmepumpe
        - 2.350 MWh (28 %)
        - 0 MWh
      * - Wärmegestehungskosten
        - 190 €/MWh
        - 114 / 136 €/MWh (Netz a / b)
      * - CO₂-Emissionen
        - 1.242 t/a
        - 0 t/a

   **Anlageneinsatz:** Im Tool läuft die Sole-Wärmepumpe nicht. Die
   Optimierung setzt immer die günstigste Wärmequelle ein:

   * Die Wärme aus den Biogas-BHKW kostet 80 €/MWh.
   * Die Wärme aus der Sole-Wärmepumpe kostet bei einem Strompreis von
     240 €/MWh und einem COP von 2,8 ca. 86 €/MWh.

   Da die Biogas-BHKW mit 2,611 MW die Spitzenlast von ca. 2,47 MW allein
   decken können, gibt es keinen Grund, die Wärmepumpe zu betreiben. Im
   Bericht ist der Wärmebezug aus den Biogas-BHKW auf 6.000 MWh pro Jahr
   begrenzt. Die Wärmepumpe läuft dort mit ca. 9.000 Vollbenutzungsstunden
   in der Grundlast. Diese Jahresmengenbegrenzung lässt sich im Tool nicht
   abbilden.

   **Ökonomie:** Die Wärmegestehungskosten im Tool liegen deutlich unter den
   19 ct/kWh des Berichts. Die Unterschiede entstehen vor allem durch
   Kostenpositionen, die im Tool nicht enthalten sind:

   * Lieferung, Montage und Inbetriebnahme, Planung und Unvorhergesehenes mit
     jeweils 10 % der gesamten Investitionskosten,
   * Bauwerk und Anlagentechnik der Energiezentrale,
   * Wartungskosten von Netz, Hausanschlüssen und Anlagen,
   * Strombezug für die Pumparbeit im Netz.

   Zudem entfällt im Tool der Strombezug der Wärmepumpe. Stattdessen wird
   mehr Wärme aus den Biogas-BHKW bezogen, die nur geringfügig günstiger ist.

   **Ökologie:** Im Tool entstehen keine bilanzierten Emissionen, da die
   Biogas-BHKW als externe Wärmequelle emissionsfrei bewertet werden und die
   Wärmepumpe keinen Strom bezieht. Der Bericht weist 900 t CO₂ pro Jahr für
   den Wärmebezug aus den Biogas-BHKW und 342 t für den Strombezug aus.

Variante 2: Biogas, Solarthermie und Großwärmespeicher
------------------------------------------------------

.. dropdown:: Nach den gewählten Parametern ist keine Lösung von Variante 2 möglich!

   .. important::

      Mit einem Wärmespeicher von 15,706 MWh findet die Optimierung keine
      Lösung. Die Solarthermie liefert mit 10.000 m² ca. 3.250 MWh im Jahr,
      davon einen Großteil von Mai bis September, wenn der Wärmebedarf gering
      ist. In der Summe übersteigt der Solarertrag den Wärmebedarf in diesen
      Stunden um ca. 1.700 MWh.

      Im Tool speist die Solarthermie ihre Wärme vollständig ein, da ein
      Abregeln nicht möglich ist. Die Überschüsse müssen daher gespeichert
      werden. Ein Speicher mit 15,706 MWh ist dafür viel zu klein. Im Bericht
      werden die Überschüsse vermutlich abgeregelt oder durch ein anderes
      Lastprofil vermieden.

.. dropdown:: Eingangsdaten Variante 2 mit Speicheroptimierung

   Um Variante 2 dennoch berechnen zu können, wird die Kapazität des
   Wärmespeichers optimiert. Da die spezifischen Investitionskosten des
   kleinen Speichers aus dem Bericht für einen Großwärmespeicher nicht
   realistisch sind, werden die Standardkosten des Tools verwendet.

   .. list-table:: Geänderte Parameter des Wärmespeichers
      :header-rows: 1
      :widths: 55 45

      * - Parameter
        - Wert
      * - Kapazität optimieren
        - aktiviert
      * - Minimal / maximal installierbare Speicherkapazität
        - 0 MWh / 150.000 MWh
      * - Spezifische Investitionskosten
        - 580 €/MWh (Standardwert)

   Alle übrigen Eingaben bleiben unverändert.

.. dropdown:: Ergebnisse

   Das Versorgungssystem besteht aus den Biogas-BHKW als externer
   Wärmequelle, der Solarthermie und dem Großwärmespeicher. Strom wird
   nicht bezogen.

   .. figure:: /_static/images/anwendungsbeispiel_quartierskonzept/topologie_variante2.svg
      :alt: Versorgungssystem von Variante 2 im OWP-Tool mit externer Wärmequelle, Solarthermie und thermischem Speicher.
      :width: 50%
      :align: center

      Versorgungssystem von Variante 2 im OWP-Tool.

   .. list-table:: Kapazitäten Variante 2
      :header-rows: 1
      :widths: 60 40

      * - Anlage
        - Kapazität
      * - Externe Wärmequelle 1 (Biogas-BHKW)
        - 2,88 MW
      * - Solarthermie 1
        - 10.000 m²
      * - Wärmespeicher 1 (optimiert)
        - 665,7 MWh
      * - Be- und Entladeleistung Wärmespeicher 1
        - 166,4 MW

   Die Optimierung wählt einen Wärmespeicher mit ca. 666 MWh. Die Größe
   ergibt sich aus dem solaren Sommerüberschuss und ist damit vor allem eine
   technische Notwendigkeit und weniger eine wirtschaftliche Entscheidung.

   .. figure:: /_static/images/anwendungsbeispiel_quartierskonzept/speicherstand_variante2.svg
      :alt: Speicherstand des Wärmespeichers über das Jahr in Variante 2.
      :width: 100%
      :align: center

      Speicherstand des Wärmespeichers in Variante 2.

   Der Speicher wird von Mai bis September beladen und erreicht Anfang
   September seinen höchsten Füllstand. Im Oktober und November wird er
   wieder entladen. Der Anfangsfüllstand von 50 % wird bereits im Januar
   entnommen. Die Beladung Ende Dezember entsteht durch die Vorgabe,
   dass der Speicher am Ende des Jahres denselben Füllstand wie zu Beginn
   haben muss.

   .. figure:: /_static/images/anwendungsbeispiel_quartierskonzept/waermeproduktion_variante2.svg
      :alt: Gesamtwärmebereitstellung je Anlage in Variante 2.
      :width: 100%
      :align: center

      Gesamtwärmebereitstellung je Anlage in Variante 2.

   Die Biogas-BHKW liefern ca. 5.192 MWh und die Solarthermie ca.
   3.248 MWh. In den Wärmespeicher werden ca. 2.030 MWh eingespeichert und
   ca. 1.944 MWh wieder entnommen. Die Summe der Wärmeerzeugung liegt um die
   Speicherverluste über dem Wärmebedarf.

   .. figure:: /_static/images/anwendungsbeispiel_quartierskonzept/waermeproduktion_monatlich_variante2.svg
      :alt: Monatliche Wärmeproduktion in Variante 2 durch externe Wärmequelle, Solarthermie und Wärmespeicher.
      :width: 100%
      :align: center

      Monatliche Wärmeproduktion in Variante 2. Negative Werte zeigen die
      Beladung des Speichers.

   Von Mai bis September deckt die Solarthermie den Bedarf vollständig, im
   Winter übernehmen die Biogas-BHKW.

   .. list-table:: Ökonomische und ökologische Parameter Variante 2
      :header-rows: 1
      :widths: 60 40

      * - Kennzahl
        - Wert
      * - Investitionskosten Anlagen
        - 1.488.669 €
      * - Investitionskosten Wärmenetz (a / b)
        - 3.090.960 € / 4.648.460 €
      * - Betriebskosten Anlagen
        - 418.521 €/a
      * - Wärmegestehungskosten ohne Netz
        - 64,4 €/MWh
      * - Wärmegestehungskosten inkl. Netz (a / b)
        - 94,9 €/MWh / 117,5 €/MWh
      * - CO₂-Emissionen
        - 0 t/a

   Die Investitionskosten der Anlagen entfallen auf die Solarthermie
   und den Wärmespeicher. Die variablen Betriebskosten entstehen fast
   vollständig durch den Wärmebezug aus den Biogas-BHKW.

.. dropdown:: Vergleich mit dem Bericht

   .. list-table:: Vergleich Variante 2
      :header-rows: 1
      :widths: 46 27 27

      * - Kennzahl
        - Bericht
        - OWP-Tool
      * - Wärme Biogas-BHKW
        - 5.137 MWh (61 %)
        - 5.192 MWh (62 %)
      * - Wärme Solarthermie
        - 3.250 MWh (39 %)
        - 3.248 MWh (38 %)
      * - Speicherkapazität
        - 15,7 MWh
        - 665,7 MWh
      * - Wärmegestehungskosten
        - 180 €/MWh
        - 95 / 117 €/MWh (Netz a / b)
      * - CO₂-Emissionen
        - 825 t/a
        - 0 t/a

   **Anlageneinsatz:** Die Wärmemengen von Solarthermie und Biogas-BHKW
   stimmen sehr gut mit dem Bericht überein. Da die Solarthermie im Tool
   nicht abgeregelt werden kann, ist der Anteil der Solarthermie fest
   vorgegeben und die Biogas-BHKW decken den Rest. Der wesentliche
   Unterschied liegt in der Speichergröße: Erst die stündliche Auflösung
   zeigt, dass der solare Sommerüberschuss einen mehr als 40-mal größeren
   Speicher erfordert, als im Bericht angenommen.

   **Ökonomie:** Variante 2 ist im Tool, wie auch im Bericht, die günstigste
   Variante. Die Gründe für die insgesamt niedrigeren Kosten im Tool sind
   dieselben wie in Variante 1. Die höheren Investitionskosten des großen
   Speichers fallen dabei kaum ins Gewicht.

   **Ökologie:** Im Tool entstehen keine bilanzierten Emissionen. Der Bericht
   weist 771 t CO₂ pro Jahr für den Wärmebezug aus den Biogas-BHKW und 44 t
   für den Strombezug aus.

Variante 3: Biogas und Luft-Wärmepumpe
--------------------------------------

.. dropdown:: Ergebnisse

   Das Versorgungssystem entspricht im Aufbau Variante 1. Anstelle der
   Sole-Wärmepumpe wird eine Luft-Wärmepumpe eingesetzt.

   .. figure:: /_static/images/anwendungsbeispiel_quartierskonzept/topologie_variante3.svg
      :alt: Versorgungssystem von Variante 3 im OWP-Tool mit externer Wärmequelle, Wärmepumpe und thermischem Speicher.
      :width: 50%
      :align: center

      Versorgungssystem von Variante 3 im OWP-Tool.

   .. list-table:: Kapazitäten Variante 3
      :header-rows: 1
      :widths: 60 40

      * - Anlage
        - Kapazität
      * - Externe Wärmequelle 1 (Biogas-BHKW)
        - 2,676 MW
      * - Wärmepumpe 1 (Luft-Wärmepumpe)
        - 0,464 MW
      * - Wärmespeicher 1
        - 2,323 MWh

   .. figure:: /_static/images/anwendungsbeispiel_quartierskonzept/waermeproduktion_variante3.svg
      :alt: Gesamtwärmebereitstellung je Anlage in Variante 3.
      :width: 100%
      :align: center

      Gesamtwärmebereitstellung je Anlage in Variante 3.

   Wie in Variante 1 wird der gesamte Wärmebedarf von 8.354 MWh über die
   externe Wärmequelle gedeckt. Die Luft-Wärmepumpe wird nicht eingesetzt.

   .. list-table:: Ökonomische und ökologische Parameter Variante 3
      :header-rows: 1
      :widths: 60 40

      * - Kennzahl
        - Wert
      * - Investitionskosten Anlagen
        - 447.610 €
      * - Investitionskosten Wärmenetz (a / b)
        - 3.090.960 € / 4.648.460 €
      * - Betriebskosten Anlagen
        - 670.183 €/a
      * - Wärmegestehungskosten ohne Netz
        - 84,5 €/MWh
      * - Wärmegestehungskosten inkl. Netz (a / b)
        - 115,0 €/MWh / 137,6 €/MWh
      * - CO₂-Emissionen
        - 0 t/a

   Die Betriebskosten entsprechen nahezu denen von Variante 1. Die höheren
   Wärmegestehungskosten entstehen durch die höheren Investitionskosten der
   Luft-Wärmepumpe, obwohl diese nicht betrieben wird.

.. dropdown:: Vergleich mit dem Bericht

   .. list-table:: Vergleich Variante 3
      :header-rows: 1
      :widths: 46 27 27

      * - Kennzahl
        - Bericht
        - OWP-Tool
      * - Wärme Biogas-BHKW
        - 6.000 MWh (72 %)
        - 8.354 MWh (100 %)
      * - Wärme Luft-Wärmepumpe
        - 2.354 MWh (28 %)
        - 0 MWh
      * - Wärmegestehungskosten
        - 200 €/MWh
        - 115 / 138 €/MWh (Netz a / b)
      * - CO₂-Emissionen
        - 1.299 t/a
        - 0 t/a

   **Anlageneinsatz:** Bei einem COP von 2,3 kostet die Wärme der
   Luft-Wärmepumpe ca. 104 €/MWh und ist damit noch deutlich teurer als die
   Wärme der Biogas-BHKW (80 €/MWh) und der Sole-Wärmepumpe (ca. 86 €/MWh).
   Im Bericht liefert die Luft-Wärmepumpe dagegen 2.354 MWh, da der
   Wärmebezug aus den Biogas-BHKW auch hier auf 6.000 MWh pro Jahr begrenzt
   ist.

   **Ökonomie:** Im Bericht ist Variante 3 mit 20 ct/kWh ebenfalls die
   teuerste der drei Varianten. Die absoluten Unterschiede gehen auf
   dieselben fehlenden Kostenpositionen wie in Variante 1 zurück.

   **Ökologie:** Im Tool entstehen keine bilanzierten Emissionen. Der Bericht
   weist 900 t CO₂ pro Jahr für den Wärmebezug aus den Biogas-BHKW und 399 t
   für den Strombezug der Luft-Wärmepumpe aus. Der höhere Strombezug gegenüber
   Variante 1 ergibt sich aus dem geringeren COP.

Ergebnis einordnen
==================

.. dropdown:: Ergebnisfazit

   .. figure:: /_static/images/anwendungsbeispiel_quartierskonzept/waermeerzeugung_vergleich.svg
      :alt: Wärmeerzeugung je Variante laut Abschlussbericht und laut OWP-Tool.
      :width: 100%
      :align: center

      Wärmeerzeugung je Variante laut Abschlussbericht und laut OWP-Tool.

   .. figure:: /_static/images/anwendungsbeispiel_quartierskonzept/lcoh_vergleich_bericht.svg
      :alt: Wärmegestehungskosten inklusive Netz je Variante laut OWP-Tool für beide Netzvarianten und laut Abschlussbericht.
      :width: 100%
      :align: center

      Wärmegestehungskosten inklusive Netz je Variante.

   Die Reihenfolge der Varianten nach ihren Wärmegestehungskosten stimmt
   zwischen Bericht und Tool überein: Variante 2 ist am günstigsten,
   Variante 3 am teuersten. Die absoluten Werte und der Anlageneinsatz
   unterscheiden sich jedoch deutlich. Die Ursachen dafür sind nicht Fehler
   in einer der beiden Rechnungen, sondern unterschiedliche Annahmen und
   Methoden:

   * Der Bericht gibt den Anlageneinsatz durch die Begrenzung des
     Wärmebezugs und feste Vollbenutzungsstunden vor. Das Tool optimiert den
     Anlageneinsatz und wählt immer die günstigste Wärmequelle.
   * Der Bericht enthält Kostenpositionen, die im Tool nicht abgebildet
     werden.
   * Der Bericht rechnet mit Jahreswerten, das Tool mit einem stündlichen
     Lastprofil. Dadurch werden die zeitlichen Überschüsse der Solarthermie
     erst im Tool sichtbar.

.. dropdown:: Grenzen der Modellierung

   Bei der Interpretation sollten folgende Vereinfachungen berücksichtigt
   werden:

   * **Keine Jahresmengenbegrenzung:** Der Wärmebezug aus den Biogas-BHKW
     lässt sich nur in der Leistung, nicht in der Jahresmenge begrenzen.
   * **Biogas-BHKW als externe Wärmequelle:** Brennstoff, Stromerzeugung und
     Emissionen der Biogasanlagen werden nicht abgebildet.
   * **Keine Abregelung der Solarthermie:** Die Solarwärme muss vollständig
     genutzt oder gespeichert werden.
   * **Übertragenes Lastprofil:** Das Lastprofil von Flensburg muss nicht
     dem tatsächlichen Verlauf in Steinbergkirche entsprechen.
   * **Fehlende Kostenpositionen:** Planung, Montage, Unvorhergesehenes,
     Energiezentrale, Wartung und Pumpstrom sind nicht enthalten.
   * **Förderung des Netzes:** Die BEW-Förderung des Netzes wird über
     reduzierte spezifische Kosten berücksichtigt, da das Tool hierfür keine
     eigene Eingabe bietet.

Erkenntnisse
============

.. dropdown:: Erkenntnissgewinne

   Aus dem Anwendungsbeispiel lassen sich Antworten auf die beiden
   Fragenschwerpunkte aus der Einleitung ableiten.
   
   .. rubric:: Wie ist die Herangehensweise für die Benutzung des Tools und
      welche Herausforderungen ergeben sich im Umgang mit realen
      Anwendungsfällen?

   Ein Planungsbericht lässt sich nicht direkt in das Tool übertragen. Die
   Angaben müssen schrittweise in Eingaben für das Tool übersetzt werden:

   #. Die relevanten Angaben aus dem Bericht sammeln: Wärmebedarf, Netz,
      Anlagen, Kosten, Förderung und wirtschaftliche Randbedingungen.
   #. Die Angaben in Eingaben für das Tool umrechnen: Gesamtkosten werden in
      spezifische Kosten je Meter, MW, MWh oder m² umgerechnet und Förderungen
      abgezogen.
   #. Die realen Anlagen den Komponenten des Tools zuordnen, etwa die
      Biogas-BHKW einer externen Wärmequelle.
   #. Die Kapazitäten aus dem Bericht fest vorgeben und nur den Anlageneinsatz
      optimieren, damit die Ergebnisse vergleichbar bleiben.

   Dabei ergeben sich folgende Herausforderungen:

   * **Fehlende Angaben:** Für Steinbergkirche liegt kein stündliches
     Lastprofil vor. Auch die Be- und Entladeleistung des Speichers und die
     Daten der Luft-Wärmepumpe in Variante 2 fehlen. Diese Lücken müssen durch
     begründete Annahmen geschlossen werden.
   * **Nicht abbildbare Randbedingungen:** Die Begrenzung des Wärmebezugs auf
     6.000 MWh pro Jahr und das Abregeln der Solarthermie lassen sich im Tool
     nicht eingeben. Beides verändert den Anlageneinsatz deutlich.
   * **Unterschiedliche Kostenstrukturen:** Der Bericht enthält Zuschläge,
     Energiezentrale, Wartung und Pumpstrom. Das Tool kennt diese Positionen
     nicht und bietet keine eigene Eingabe für die Förderung des Netzes.
   * **Fehlende Lösbarkeit:** Mit den Angaben des Berichts ist Variante 2
     nicht lösbar. Erst die Optimierung der Speicherkapazität führt zu einem
     Ergebnis.

   .. rubric:: Wie gut und in welcher Form lassen sich reale Ergebnisse
      reproduzieren und kann durch das Arbeiten mit dem Tool das Verständnis
      für die Planung erhöht werden?

   Die Ergebnisse des Berichts lassen sich in ihrer Tendenz, aber nicht in
   ihren absoluten Werten reproduzieren. Gerade die Abweichungen tragen dabei
   zum Verständnis der Planung bei:

   * **Die Reihenfolge der Varianten lässt sich reproduzieren, die absoluten
     Werte nicht.** Variante 2 ist im Tool wie im Bericht am günstigsten,
     Variante 3 am teuersten. Die Wärmegestehungskosten liegen im Tool jedoch
     deutlich niedriger. Für einen Variantenvergleich ist das Tool gut
     geeignet, für die Kostenschätzung eines konkreten Projekts müssen
     zusätzliche Kostenpositionen berücksichtigt werden.
   * **Der Anlageneinsatz lässt sich nur reproduzieren, wenn alle
     Randbedingungen abbildbar sind.** In Variante 2 stimmen die Wärmemengen von Solarthermie und
     Biogas-BHKW sehr gut mit dem Bericht überein. In Variante 1 und 3 weicht
     der Einsatz deutlich ab, da die Jahresmengenbegrenzung fehlt.
   * **Optimierung und Vorgabe führen zu unterschiedlichen Ergebnissen.** Wird
     der Anlageneinsatz wie im Bericht vorgegeben, laufen auch teurere Anlagen.
     Das Tool setzt dagegen nur die günstigsten Anlagen ein. Dadurch wird
     sichtbar, welche Randbedingungen den Anlageneinsatz im Bericht bestimmen.
   * **Die stündliche Auflösung deckt technische Anforderungen auf.** Der
     solare Sommerüberschuss in Variante 2 erfordert einen deutlich größeren
     Speicher, als im Bericht angenommen wurde.
   * **Unterschiede zum Bericht erhöhen das Verständnis der Planung.** Die
     Abweichungen zwingen dazu, die Annahmen des Berichts zu hinterfragen, und
     machen so deutlich, welche Faktoren das Ergebnis maßgeblich bestimmen.