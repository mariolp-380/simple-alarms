# Simple Alarms

![Version](https://img.shields.io/badge/version-0.9.0-brightgreen)
![License](https://img.shields.io/badge/license-GPLv3+-green)
![Platform](https://img.shields.io/badge/platform-Linux-blue)
![GTK](https://img.shields.io/badge/GTK-4-blue)
![Flatpak](https://img.shields.io/badge/Flatpak-supported-blue)

A lightweight native alarm clock, calendar and Pomodoro timer
for the GNOME desktop.

Developed by Mario Pontes, from Brazil.

## Screenshots

Screenshots from version 0.9.0.

### Alarms and alarm editor

| Alarms | Alarm editor |
|---|---|
| ![Alarms](screenshots/alarms.png) | ![Editor](screenshots/editor.png) |

### Calendar — Month and week

| Monthly calendar | Weekly calendar |
|---|---|
| ![Monthly calendar](screenshots/calendar-month.png) | ![Weekly calendar](screenshots/calendar-week.png) |

### Calendar — Three days and day

| Three-day calendar | Daily calendar |
|---|---|
| ![Three-day calendar](screenshots/calendar-three-days.png) | ![Daily calendar](screenshots/calendar-day.png) |

### Audio selection and Pomodoro

| Audio selection | Pomodoro |
|---|---|
| ![Sounds](screenshots/sounds.png) | ![Pomodoro](screenshots/pomodoro.png) |

### About

![About Simple Alarms](screenshots/about.png)

## Features

- Native GTK4 and Libadwaita interface
- Real-time clock and date
- Multiple alarms
- Recurring alarms by weekday
- Date-specific alarms
- Integrated alarm calendar
- Monthly, weekly, three-day and daily views
- Eight customizable alarm colors
- Chronological agenda grouped by date
- Persistent calendar view preferences
- Automatic calendar refresh
- Individual alarm controls
- Classic alarm, rooster and lion sounds
- Audio preview
- Silent alarms
- Snooze for 1, 5 or 10 minutes
- Continuous alarm playback for up to 10 minutes
- Pomodoro timers: 5, 10, 20 and 30 minutes
- Pause, resume and reset
- Local JSON storage
- No internet connection required
- Configurable background execution
- Optional system tray integration
- Portal-based automatic startup
- Optional hidden startup
- No additional background daemon

## Technology

- Python
- GTK4
- Libadwaita
- GStreamer
- Flatpak
- GNOME Runtime 51

## Installation

Download the latest stable Flatpak bundle from the
[Releases page](https://github.com/mariolp-380/simple-alarms/releases).

Version 0.9.0 introduces an integrated alarm calendar and configurable background execution.

Install the required runtime:

    flatpak install --user flathub org.gnome.Platform//51

Install the downloaded bundle:

    flatpak install --user ./Simple-Alarms-0.9.0-x86_64.flatpak

Run the application:

    flatpak run io.github.mariolp_380.SimpleAlarms

## Build from source

Requires Flatpak, Flathub and Flatpak Builder.

    flatpak install --user flathub org.gnome.Sdk//51
    flatpak install --user flathub org.gnome.Platform//51
    flatpak install --user flathub org.flatpak.Builder

    git clone https://github.com/mariolp-380/simple-alarms.git
    cd simple-alarms

    flatpak run org.flatpak.Builder --user --install \
      --force-clean --repo=repo build-dir \
      io.github.mariolp_380.SimpleAlarms.yml

## Automated tests

Run the regression test suite from the project directory:

    PYTHONPATH=src python3 -m unittest discover -s tests -v

The suite contains 40 tests covering scheduling, calendar
occurrences, colors, preferences and local storage.

No additional Python dependencies are required.

## Limitations

The application must remain running for alarms to work.
Closing the window does not necessarily terminate the
application when background execution is enabled.

It does not wake a suspended or powered-off computer.
Snoozed alarms and Pomodoro sessions are not restored
after the application exits.

The current application interface is in Brazilian Portuguese.

## License

The application code and original project assets are
licensed under GPL-3.0-or-later, except where otherwise noted.

Third-party audio files retain their original licenses:

- Rooster crowing: Filo gèn', CC BY-SA 4.0.
- Lion roar: த*உழவன், public domain.

See sounds/CREDITS.txt for attribution and source links.

AppStream metadata is licensed under CC0-1.0.

## Português

Simple Alarms é um despertador, calendário e temporizador
Pomodoro nativo para o GNOME, desenvolvido com Python,
GTK4, Libadwaita e GStreamer.

A versão 0.9.0 inclui:

- Calendário integrado.
- Visualizações mensal, semanal, de três dias e diária.
- Oito cores personalizáveis.
- Alarmes com data específica ou recorrentes.
- Agenda cronológica agrupada por datas.
- Sons individuais e função soneca.
- Temporizador Pomodoro.
- Execução em segundo plano configurável.
- Inicialização automática.
- 40 testes automatizados.

O aplicativo precisa permanecer em execução para
que os alarmes funcionem. Não desperta computadores
suspensos ou desligados.

A integração com a bandeja e a execução em segundo plano
estão em fase final de validação.

## Author

Mario Pontes

Brazil

https://github.com/mariolp-380

Developed with AI-assisted programming.

Copyright 2026 Mario Pontes.
