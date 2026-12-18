~~~~~~~~~~~~~
Wärmespeicher
~~~~~~~~~~~~~

Dieses Anwendungsbeispiel zeigt, wie mit dem *owp-tool* die Größe eines
saisonalen Wärmespeichers für ein kleines Wärmenetz bestimmt werden kann. Es
basiert auf einem im 5. Workshop durchgeführten Praxisbeispiel. Zunächst
werden die Eingangsdaten festgelegt und der Anlagenpark im Tool abgebildet.
Anschließend werden drei aufeinander aufbauende Simulationen durchgeführt und
nach jedem Schritt ausgewertet.

Jeder Schritt beginnt mit einer Aufgabe aus dem Workshop. Die zugehörigen
Eingaben im Tool sind in ausklappbaren Abschnitten hinterlegt. So kann jede
Aufgabe zunächst selbst bearbeitet und anschließend mit den Eingaben
abgeglichen werden. Falls eine allgemeine Einführung in die Bedienung des 
Tools benötigt wird, ist diese im Tutorial
:doc:`/Erste_Schritte/Erstes_Energiesystem` zu finden.

Schritt 1: Wärme und Netz
=========================

.. admonition:: Aufgabe

   Eine Energiegenossenschaft plant die Errichtung eines zentralen
   Wärmespeichers. Grundlage der Planung ist eine angenommene Anschlussrate
   von 500 Haushalten. Dabei liegt kein Fokus auf den wirtschaftlichen und
   technischen Aspekten des Wärmenetzes, das ca. 12 km lang sein soll.

   **Wie sind die Wärmeversorgungs- und Wärmenetzdaten zu definieren?**

.. dropdown:: Eingangsdaten Wärme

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
        - 500 Haushalte

   .. important::

      In diesem Praxisbeispiel sind eine Reihe von Eingangsdaten vorgegeben.
      Bei den anderen müssen entsprechende Parameter angenommen werden, um die
      Simulation durchführen zu können.

.. dropdown:: Eingangsdaten Netz

   .. list-table:: Eingangsdaten Netz
      :header-rows: 1
      :widths: 55 45

      * - Parameter
        - Wert
      * - Kalkulationsmethode
        - Spezifische Kosten
      * - Trassenlänge
        - 12 km
      * - Spezifische Investitionskosten
        - 1.200 €/m
      * - Spezifische fixe Netzkosten
        - 100 €/m
      * - Spezifische variable Netzkosten
        - 0,10 €/MWh

   .. important::
   
      Die Netzkosten beeinflussen die Optimierung nicht, da sie in allen
      Varianten gleich sind. Sie gehen aber in die Wärmegestehungskosten
      inklusive Netz ein.

Schritt 2: Anlagenpark
======================

.. admonition:: Aufgabe

   Das Wärmesystem besteht aus sechs gleichartigen BHKW, einer
   Solarthermieanlage und einem Pufferspeicher. Zusätzlich kann
   Abwärme eines mit Biogas betriebenen BHKW gekauft werden. Optional kann das
   System um einen Hackschnitzelkessel erweitert werden. Auf dieser Grundlage
   soll die Größe eines saisonalen Speichers ermittelt werden.

   **Wie ist der zu betrachtende Anlagenpark zu konfigurieren?**

.. dropdown:: Eingangsdaten Anlagenpark

   Nicht jede Anlage des Praxisbeispiels ist als eigene Komponente im Tool
   vorhanden. Der Anlagenpark wird deshalb wie folgt abgebildet:

   .. list-table:: Abbildung des Anlagenparks
      :header-rows: 1
      :widths: 35 35 30

      * - Reale Anlage
        - Komponente im Tool
        - Kapazität
      * - 6 BHKW mit je 90 kW
        - Blockheizkraftwerk 1
        - fest
      * - Solarthermie
        - Solarthermie 1
        - fest
      * - Abwärme aus dem Biogas-BHKW
        - Externe Wärmequelle 1
        - fest
      * - Hackschnitzelkessel
        - Externe Wärmequelle 2
        - optimiert
      * - Pufferspeicher
        - Wärmespeicher 1
        - fest
      * - Saisonaler Speicher
        - Wärmespeicher 2
        - optimiert

   .. important::

      Einige Vereinfachungen sind dabei wichtig für die spätere Interpretation:

      * Die sechs BHKW werden zu einer Anlage zusammengefasst. Damit kann das 
        Modell die Leistung stufenlos zwischen der Mindestlast und der 
        aufsummierten Kapazität wählen, statt einzelne Anlagen zu- und 
        abzuschalten.
      * Die Modellierung von sechs einzelnen BHKW kann auch durchgeführt 
        werden. Die nachfolgend beschriebenen Ergebnisse basieren auf der 
        Vereinfachung.
      * Der Hackschnitzelkessel wird als externe Wärmequelle abgebildet.
        Brennstoff und Betrieb sind vollständig in den variablen Kosten
        enthalten. Emissionen werden für ihn nicht bilanziert.
      * Hinter dem saisonalen Speicher ist eine Wärmepumpe vorgesehen, die den
        Speicher auf Netztemperatur hebt. Sie wird nicht als eigene Anlage
        modelliert, sondern über die variablen Betriebskosten des Speichers
        berücksichtigt.

Schritt 3: Anlagenparameter
===========================

.. admonition:: Aufgabe

   Für die Anlagen sind folgende Daten bekannt:

   * **BHKW:** Anzahl 6, Leistung 90 kW, Wärmeausbeute 60 %,
     Stromausbeute 30 %
   * **Solarthermie:** Kollektorfläche 3.000 m², Kollektorwirkungsgrad 50 %,
     rel. Investitionskostenförderung 50 %
   * **Abwärme:** Leistung 3,2 MW, Investitionskosten 350.000 €/MW,
     var. Betriebskosten 18 €/MWh
   * **Hackschnitzelkessel:** maximale Leistung 2,5 MW, Investitionskosten
     350.000 €/MW, var. Betriebskosten 18 €/MWh
   * **Pufferspeicher:** Kapazität 145 MWh, Verhältnis von
     Be-/Entladeleistung zur Kapazität 0,15, rel.
     Investitionskostenförderung 30 %
   * **Saisonaler Speicher:** Verhältnis von Be-/Entladeleistung zur
     Kapazität 0,15, Investitionskosten 320 €/MWh, rel.
     Investitionskostenförderung 40 %, var. Betriebskosten 25 €/MWh

   **Wie sind die anderen Parameter der Wärmeversorgungsanlagen zu wählen?**

.. dropdown:: Eingangsdaten Wärmeerzeuger

   Alle nicht genannten Parameter bleiben auf den Standardwerten.

   .. list-table:: Parameter der Wärmeerzeuger
      :header-rows: 1
      :widths: 30 45 25

      * - Anlage
        - Parameter
        - Wert
      * - Blockheizkraftwerk 1
        - Installierte Leistung
        - 0,54 MW
      * -
        - Wärmeausbeute
        - 60 %
      * -
        - Stromausbeute
        - 30 %
      * - Solarthermie 1
        - Installierte Kollektorfläche
        - 3.000 m²
      * -
        - Kollektorwirkungsgrad
        - 50 %
      * -
        - Rel. Investitionskostenförderung
        - 50 %
      * - Externe Wärmequelle 1
        - Installierte Leistung
        - 3,2 MW
      * - (Abwärme)
        - Spezifische Investitionskosten
        - 350.000 €/MW
      * -
        - Variable Betriebskosten
        - 18 €/MWh
      * - Externe Wärmequelle 2
        - Kapazität optimieren
        - aktiviert
      * - (Hackschnitzelkessel)
        - Minimal / maximal installierbare Leistung
        - 0 MW / 2,5 MW
      * -
        - Spezifische Investitionskosten
        - 350.000 €/MW
      * -
        - Variable Betriebskosten
        - 18 €/MWh

.. dropdown:: Eingangsdaten Wärmespeicher

   .. list-table:: Parameter der Wärmespeicher
      :header-rows: 1
      :widths: 46 27 27

      * - Parameter
        - Wärmespeicher 1 (Puffer)
        - Wärmespeicher 2 (saisonal)
      * - Kapazität optimieren
        - deaktiviert
        - aktiviert
      * - Installierte Speicherkapazität
        - 145 MWh
        - –
      * - Minimal / maximal installierbare Speicherkapazität
        - –
        - 0 MWh / 150.000 MWh
      * - Verhältnis Be- bzw. Entladeleistung zur Kapazität
        - 0,15
        - 0,15
      * - Spezifische Investitionskosten
        - Standardwert
        - 320 €/MWh
      * - Rel. Investitionskostenförderung
        - 30 %
        - 40 %
      * - Variable Betriebskosten
        - Standardwert
        - 25 €/MWh
      * - Ausgeglichener Speicher über Betrachtungsperiode
        - aktiviert
        - aktiviert
      * - Initialspeicherstand
        - 50 %
        - 50 %

   .. important::

      Die variablen Betriebskosten des saisonalen Speichers von 25 €/MWh
      enthalten die Kosten der nachgeschalteten Wärmepumpe. Im Tool fallen
      variable Speicherkosten sowohl beim Beladen als auch beim Entladen an.
      Eine Megawattstunde, die eingespeichert und wieder entnommen wird, 
      kostet damit 50 €.

Schritt 4: Energieversorgung
============================

.. admonition:: Aufgabe

   Für die Energieversorgung werden konstante Preise angenommen. Elektrizität
   kostet 180 €/MWh, für die Strompreisbestandteile werden die Kosten aus dem
   Jahr 2024 angesetzt. Erdgas kostet 75 €/MWh, hinzu kommt ein CO₂-Preis von
   30 €/t CO₂.

   **Wie sind die Daten im Reiter Versorgung und Sonstiges zu wählen?**

.. dropdown:: Eingangsdaten Energieversorgung

   .. list-table:: Annahmen für die Energieversorgung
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
        - 180 €/MWh
      * - Berücksichtigung Strompreisbestandteile
        - ja
      * - Jahr der Strompreisbestandteile
        - 2024
      * - Emissionsbilanzierung Strom
        - variabel
      * - Jahr der Emissionsdaten
        - 2024
      * - Gaspreisvariante
        - konstant
      * - Gaspreis
        - 75 €/MWh
      * - Emissionsfaktor Erdgas
        - 0,2012 t CO₂/MWh
      * - CO₂-Preisvariante
        - konstant
      * - CO₂-Preis
        - 30 €/t CO₂

.. dropdown:: Eingangsdaten Sonstiges

   Im Reiter Sonstiges werden die Standardwerte übernommen, insbesondere
   ein Kapitalzins von 5 %, eine Betrachtungsdauer von 20 Jahren, der Solver
   ``HiGHS`` und ein MIP Gap von 2 %.

Simulation 1: Ausgangssystem
============================

.. admonition:: Aufgabe

   Führe die erste Simulation durch und beantworte folgende Fragen:

   * Welche Größe hat der zu installierende saisonale Speicher?
   * Welche Kapazitäten haben die anderen Wärmeversorgungsanlagen und wie ist
     deren Betrieb?
   * Wie sind die ökonomischen und ökologischen Ergebnisse zu interpretieren?

.. dropdown:: Ergebnis: Welche Größe hat der saisonale Speicher?

   Unter den Annahmen von Simulation 1 wird kein saisonaler Speicher gebaut.
   Auch der Hackschnitzelkessel wird nicht installiert.

   .. list-table:: Optimierte Kapazitäten in Simulation 1
      :header-rows: 1
      :widths: 50 50

      * - Anlage
        - Kapazität
      * - Abwärme
        - 3,2 MW
      * - Hackschnitzelkessel
        - 0 MW
      * - Blockheizkraftwerk
        - 0,54 MW
      * - Solarthermie
        - 3.000 m²
      * - Saisonaler Speicher
        - 0 MWh
      * - Pufferspeicher
        - 145 MWh

.. dropdown:: Ergebnis: Wie werden die Anlagen eingesetzt?

   .. figure:: /_static/images/anwendungsbeispiel_waermespeicher/waermebereitstellung_lauf1.svg
      :alt: Monatliche Wärmebereitstellung in Simulation 1 durch Abwärme und Solarthermie.
      :width: 100%
      :align: center

      Monatliche Wärmebereitstellung in Simulation 1.

   Die Wärme wird zu ca. 83 % durch Abwärme (8.810 MWh) und zu ca. 17 % durch
   Solarthermie (1.791 MWh) bereitgestellt. Die BHKW laufen nicht. Das lässt
   sich mit den Wärmekosten pro MWh erklären:

   * Abwärme kostet 18 €/MWh.
   * Beim BHKW kostet der Brennstoff je MWh Wärme
     (75 €/MWh + 30 €/t · 0,2012 t/MWh) / 0,6 ≈ 135 €. Gleichzeitig entsteht je
     MWh Wärme 0,5 MWh Strom. Für diesen fallen 7,5 €/MWh variable
     Betriebskosten an, er wird aber zum Strompreis zuzüglich vermiedener
     Netznutzungsentgelte (7 €/MWh) verkauft. Bei 180 €/MWh ergibt sich netto
     ein Wärmepreis von ca. 45 €/MWh.

   Da die Abwärmequelle mit 3,2 MW die maximale Wärmelast von 3,13 MW allein
   decken kann, ist sie in jeder Stunde günstiger als das BHKW. Aus demselben
   Grund lohnt sich der Hackschnitzelkessel nicht: Er hätte dieselben variablen
   Kosten wie die Abwärme, würde aber zusätzliche Investitionen verursachen.

   Der Solarertrag von 3.000 m² übersteigt den Wärmebedarf nur in einzelnen
   Sommerstunden. Die Überschüsse von insgesamt ca. 490 MWh im Jahr kann der
   Pufferspeicher über wenige Stunden bis Tage verschieben. Für einen saisonalen
   Speicher gibt es daher weder einen technischen noch einen wirtschaftlichen
   Bedarf.

.. dropdown:: Ergebnis: Wie sind die ökonomischen und ökologischen Ergebnisse einzuordnen?

   Die Wärmegestehungskosten liegen bei **28,4 €/MWh** ohne Netz und bei
   **250,7 €/MWh** inklusive Netz. Der große Unterschied entsteht durch die
   Netzkosten: 12 km mit 1.200 €/m Investition und 100 €/m fixen Kosten führen
   bei nur 10.600 MWh Jahreswärmebedarf zu ca. 222 €/MWh. Da das Netz in allen
   Simulationen gleich ist, werden die Varianten im Folgenden anhand der
   Wärmegestehungskosten ohne Netz verglichen.

   Da weder Gas verbrannt noch Strom bezogen wird, entstehen in Simulation 1
   keine bilanzierten Emissionen. Die Abwärme aus dem Biogas-BHKW und die
   Solarthermie werden im Tool emissionsfrei bewertet.

Simulation 2: Mehr Solarthermie und höherer Strompreis
======================================================

.. admonition:: Aufgabe

   In Zukunft wird erwogen, die Solarthermiefläche auf 12.500 m² zu erhöhen.
   Zudem soll in der nächsten Simulation ein konservativerer
   Elektrizitätspreis von 250 €/MWh angenommen werden. Führe die zweite
   Simulation durch und beantworte folgende Fragen:

   * Welchen Einfluss hat der saisonale Speicher auf die
     Simulationsergebnisse?
   * Welche Kapazitäten haben die anderen Wärmeversorgungsanlagen und wie ist
     deren Betrieb?
   * Wie sind die ökonomischen und ökologischen Ergebnisse zu interpretieren?

.. dropdown:: Eingangsdaten Simulation 2

   Für die zweite Simulation werden zwei Annahmen verändert:

   * Im Reiter Anlagen wird die Kollektorfläche der Solarthermie auf
     12.500 m² erhöht.
   * Im Reiter Versorgung wird ein Strompreis von 250 €/MWh angenommen.

   Alle übrigen Eingaben bleiben unverändert. Anschließend wird die
   Optimierung erneut gestartet.

   .. important::

    Im Praxisbeispiel war der höhere Strompreis als konservative Annahme
    gedacht. In diesem Modell gibt es aber keinen Stromverbraucher, da die
    Wärmepumpe hinter dem Speicher über dessen variable Kosten abgebildet wird.
    Der Strompreis wirkt daher nur auf die Erlöse der BHKW. Ein höherer
    Strompreis macht das System hier wirtschaftlich günstiger, nicht
    teurer.

.. dropdown:: Ergebnis: Welchen Einfluss hat der saisonale Speicher?

   In Simulation 2 wird ein saisonaler Speicher mit ca. 2.774 MWh gebaut. Der
   Hackschnitzelkessel wird weiterhin nicht installiert.

   .. figure:: /_static/images/anwendungsbeispiel_waermespeicher/waermebedarf_solarertrag.svg
      :alt: Monatlicher Wärmebedarf im Vergleich zum solaren Wärmeertrag bei 3.000 und 12.500 m² Kollektorfläche.
      :width: 100%
      :align: center

      Monatlicher Wärmebedarf und solarer Wärmeertrag bei 3.000 m² und 12.500 m²
      Kollektorfläche.

   Dieses lässt sich vor allem durch einen Vergleich von Wärmebedarf und 
   Solarertrag erklären. Mit 12.500 m² liefert die Solarthermie ca. 7.460 MWh
   im Jahr, davon einen Großteil von Mai bis September, wenn der Wärmebedarf 
   gering ist. Insgesamt entsteht ein Überschuss von ca. 5.000 MWh.

   Im Tool speist die Solarthermie ihre Wärme vollständig ein, da ein Abregeln
   nicht möglich ist. Die Überschüsse müssen daher gespeichert werden.
   Dementsprechend wird der saisonale Speicher so groß gewählt, dass er den
   Sommerüberschuss aufnehmen kann. Seine Größe ist damit vor allem eine 
   technische Notwendigkeit und weniger eine wirtschaftliche Entscheidung.

   .. figure:: /_static/images/anwendungsbeispiel_waermespeicher/speicherstand_saisonal_lauf2.svg
      :alt: Füllstand des saisonalen Speichers über das Jahr in Simulation 2.
      :width: 100%
      :align: center

      Füllstand des saisonalen Speichers in Simulation 2.

   Der Speicher wird von Mai bis September beladen und erreicht Ende September
   seinen höchsten Füllstand. Im Winter wird er wieder entladen. Von ca.
   3.060 MWh eingespeicherter Wärme werden ca. 2.430 MWh wieder entnommen. Die
   Differenz von ca. 630 MWh sind Wärmeverluste über die lange Speicherdauer.

.. dropdown:: Ergebnis: Welche Kapazitäten haben die anderen Anlagen und wie ist deren Betrieb?

   .. figure:: /_static/images/anwendungsbeispiel_waermespeicher/waermebereitstellung_lauf2.svg
      :alt: Monatliche Wärmebereitstellung in Simulation 2 mit Solarthermie, BHKW, Abwärme und saisonalem Speicher.
      :width: 100%
      :align: center

      Monatliche Wärmebereitstellung in Simulation 2. Negative Werte zeigen die
      Beladung der Speicher.

   Der Anlageneinsatz verändert sich deutlich:

   * Die Solarthermie liefert ca. 66 % der erzeugten Wärme und deckt den Bedarf
     im Sommer vollständig.
   * Die BHKW laufen jetzt in ca. 4.560 Stunden, jeweils mit voller Leistung
     und ausschließlich von Oktober bis April. Bei 250 €/MWh Strompreis sinkt
     ihr Wärmepreis rechnerisch auf ca. 10 €/MWh und liegt damit unter dem der
     Abwärme. Der Umschlagpunkt liegt bei einem Strompreis von ca. 235 €/MWh.
   * Die Abwärme wird nur noch in ca. 970 Stunden genutzt, vor allem im Januar
     und November.

.. dropdown:: Ergebnis: Wie sind die ökonomischen und ökologischen Ergebnisse einzuordnen?

   Die Wärmegestehungskosten steigen auf 37,5 €/MWh ohne Netz:

   * Die Solarthermie erhöht die Wärmegestehungskosten durch höhere 
     Investitionen, die durch die zusätzliche Kollektorfläche und den dadurch 
     erzwungenen saisonalen Speicher verursacht werden. Die eingesparte Abwärme
     wiegt das nicht auf, da die Abwärme mit 18 €/MWh bereits günstig ist und
     ein Teil der Solarwärme als Speicherverlust verloren geht.
   * Demgegenüber senkt der höhere Strompreis die Wärmegestehungskosten, weil 
     sich der Betrieb der BHKW nun durch die Stromerlöse lohnt.

   In Simulation 2 überlagern sich beide Effekte. Insgesamt überwiegt die
   Kostensteigerung durch Solarthermie und saisonalen Speicher.

   Durch den BHKW-Betrieb entstehen nun Emissionen. Durch 4.100 MWh Erdgas 
   werden ca. 825 t CO₂ verursacht. Für den eingespeisten Strom (ca. 1.230 MWh)
   werden ca. 426 t CO₂ gutgeschrieben, da er Strom aus dem Strommix ersetzt.
   Netto ergeben sich damit ca. 399 t CO₂.

Simulation 3: Geringere Speicherkosten
======================================

.. admonition:: Aufgabe

   Die variablen Betriebskosten des Speichers sollen ohne die Kosten der
   Wärmepumpe berücksichtigt werden, wodurch sich ein Wert für die variablen
   Betriebskosten des Speichers von 2,5 €/MWh ergibt. Führe die dritte
   Simulation durch und interpretiere die Ergebnisse hinsichtlich:

   * Kapazität des saisonalen Speichers,
   * Kapazitäten und Einsatz aller Anlagen,
   * ökonomischer und ökologischer Ergebnisse.

.. dropdown:: Eingangsdaten Simulation 3

   Für die dritte Simulation werden im Reiter Anlagen die variablen
   Betriebskosten des saisonalen Speichers auf 2,5 €/MWh gesenkt. Alle übrigen
   Eingaben aus Simulation 2 bleiben unverändert.

.. dropdown:: Ergebnis: Kapazität des saisonalen Speichers

   Die Kapazität des saisonalen Speichers bleibt mit ca. 2.774 MWh exakt
   gleich. Das bestätigt, dass die Speichergröße in diesem Beispiel durch den
   solaren Sommerüberschuss bestimmt wird und nicht durch die Betriebskosten
   des Speichers.

.. dropdown:: Ergebnis: Kapazitäten und Einsatz aller Anlagen

   Die Kapazitäten aller Anlagen sind identisch mit Simulation 2. Verändert hat
   sich aber die Reihenfolge, in der der Speicher entladen wird (siehe
   Abbildungen zum Speicherfüllstand in Simulation 2 und 3):

   * In Simulation 2 ist das Entladen des Speichers mit 25 €/MWh teurer als die
     Abwärme mit 18 €/MWh. Im Januar wird deshalb zunächst die Abwärme genutzt
     und der Speicher erst ab Ende Januar entladen.
   * In Simulation 3 ist das Entladen mit 2,5 €/MWh günstiger als jede andere
     Wärmequelle. Der Speicher wird deshalb ab Jahresbeginn entladen und ist
     bereits Mitte Februar leer. Danach übernimmt die Abwärme.

   .. figure:: /_static/images/anwendungsbeispiel_waermespeicher/waermebereitstellung_lauf3.svg
      :alt: Monatliche Wärmebereitstellung in Simulation 3.
      :width: 100%
      :align: center

      Monatliche Wärmebereitstellung in Simulation 3. Negative Werte zeigen die
      Beladung der Speicher.

   .. figure:: /_static/images/anwendungsbeispiel_waermespeicher/speicherstand_saisonal_lauf3.svg
      :alt: Füllstand des saisonalen Speichers über das Jahr in Simulation 3.
      :width: 100%
      :align: center

      Füllstand des saisonalen Speichers in Simulation 3.

   Die BHKW laufen mit ca. 4.680 Stunden etwas länger als in Simulation 2.

.. dropdown:: Ergebnis: Ökonomische und ökologische Ergebnisse

   Die Wärmegestehungskosten sinken auf 30,8 €/MWh ohne Netz. Die
   variablen Betriebskosten des Speichers fallen von ca. 77.000 € auf ca.
   7.800 € im Jahr. Die Emissionen steigen durch den etwas längeren 
   BHKW-Betrieb leicht auf netto ca. 410 t CO₂ (846 t aus Erdgas abzüglich 
   436 t Gutschrift für den eingespeisten Strom).

Ergebnis einordnen
==================

.. dropdown:: Ergebnisfazit

    Unter den gewählten Annahmen lohnt sich ein saisonaler Speicher für die 
    Energiegenossenschaft wirtschaftlich nicht von selbst. Er wird nur gebaut, 
    wenn die Solarthermiefläche so groß ist, dass im Sommer deutlich mehr Wärme
    erzeugt als verbraucht wird. In diesem Fall ist der Speicher technisch
    notwendig, um die Solarwärme aufzunehmen. Die günstigste Variante ist das
    Ausgangssystem mit einem höheren Strompreis, ohne zusätzliche Solarthermie
    und ohne saisonalen Speicher.

.. dropdown:: Grenzen der Modellierung

   Bei der Interpretation sollten folgende Vereinfachungen berücksichtigt werden:

   * **Keine Abregelung der Solarthermie:** Die Solarwärme muss vollständig
     genutzt oder gespeichert werden. Wäre eine Abregelung möglich, würde das
     Modell den Speicher eventuell kleiner wählen und einen Teil der Solarwärme
     verwerfen.
   * **Wärmepumpe hinter dem Speicher:** Sie ist nur über die variablen
     Speicherkosten abgebildet. Ihr Strombedarf, ihre Leistung und ihre
     Investitionskosten gehen nicht in das Modell ein.
   * **Zusammengefasste BHKW:** Die sechs Einzelanlagen werden als eine Anlage
     modelliert.
   * **Hackschnitzelkessel als externe Wärmequelle:** Brennstoffkosten und
     Emissionen werden nicht getrennt abgebildet.
   * **Be- und Entladeleistung des saisonalen Speichers:** Das Verhältnis von
     0,15 erlaubt bei 2.774 MWh eine Leistung von über 400 MW. Diese Grenze ist
     im Modell nicht wirksam, für eine reale Auslegung aber unrealistisch hoch.
   * **Speicherverluste:** Die relativen Verluste von 0,005 % je Stunde
     summieren sich über die lange Speicherdauer auf ca. 20 % der
     eingespeicherten Wärme.

   Für eine reale Planung wären zusätzlich unter anderem die Temperaturniveaus
   von Speicher und Netz, die Auslegung der Wärmepumpe, konkrete
   Investitionsangebote und Förderbedingungen zu untersuchen.

Erkenntnisse
============

.. dropdown:: Erkenntnissgewinne

   Aus dem Anwendungsbeispiel lassen sich folgende Erkenntnisse ableiten:

   * **Reale Anlagen lassen sich auf vorhandene Komponenten abbilden.** Mehrere
     gleichartige BHKW werden zu einer Anlage zusammengefasst, Abwärme und
     Hackschnitzelkessel als externe Wärmequellen und die Wärmepumpe hinter dem
     Speicher über dessen variable Betriebskosten. Jede dieser Vereinfachungen
     muss bei der Interpretation der Ergebnisse berücksichtigt werden.
   * **Die Speichergröße folgt nicht immer aus der Wirtschaftlichkeit.** Ob und
     wie groß der saisonale Speicher gebaut wird, hängt in diesem Beispiel vor
     allem vom solaren Sommerüberschuss ab. Da die Solarthermie nicht abgeregelt
     werden kann, erzwingt sie den Speicher.
   * **Einzelne Annahmen können das Ergebnis stark verändern.** Der Strompreis
     entscheidet darüber, ob die BHKW oder die Abwärme die Grundlast übernehmen.
     Die Speicherkosten verändern nicht die Speichergröße, aber den Zeitpunkt der
     Entladung und die Wärmegestehungskosten.
   * **Annahmen sollten einzeln verändert werden.** Werden mehrere Annahmen
     gleichzeitig geändert, lassen sich ihre Wirkungen nicht einfach voneinander
     trennen. Wenn die Änderungen in Simulation 2 einzeln durchgeführt worden
     wären, wäre die Interpretation der Ergebnisse einfacher.
   * **Die Grenzen der Abbildung bestimmen die Aussagekraft.** Ergebnisse wie die
     Speichergröße sollten immer vor dem Hintergrund der Modellannahmen
     eingeordnet werden.
