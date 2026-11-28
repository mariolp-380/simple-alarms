# Simple Alarms

![Version](https://img.shields.io/badge/version-0.7.0-blue)
![License](https://img.shields.io/badge/license-GPLv3+-green)
![Platform](https://img.shields.io/badge/platform-Linux-blue)
![GTK](https://img.shields.io/badge/GTK-4-blue)
![Flatpak](https://img.shields.io/badge/Flatpak-supported-blue)

A lightweight native alarm clock and Pomodoro timer
for the GNOME desktop.

Developed by Mario Pontes, from Brazil.

## Screenshots

### Alarms and alarm editor

| Alarms | Alarm editor |
|---|---|
| ![Alarms](screenshots/alarms.png) | ![Editor](screenshots/editor.png) |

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
- No additional background daemon

## Technology

- Python
- GTK4
- Libadwaita
- GStreamer
- Flatpak
- GNOME Runtime 51

## Installation

Download the Flatpak bundle from the Releases page
once it becomes available.

Install the required runtime:

    flatpak install --user flathub org.gnome.Platform//51

Install the downloaded bundle:

    flatpak install --user ./Simple-Alarms-0.7.0-x86_64.flatpak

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

## Limitations

The application must remain running for alarms to work.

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

## Portugues

Simple Alarms e um despertador e temporizador Pomodoro
nativo para o GNOME, desenvolvido com Python, GTK4,
Libadwaita e GStreamer.

O projeto busca oferecer uma interface simples,
funcional e integrada ao desktop Linux.

Possui alarmes recorrentes, sons personalizados por
alarme, funcao soneca e temporizador Pomodoro.

O aplicativo precisa permanecer em execucao para
que os alarmes funcionem.

## Author

Mario Pontes

Brazil

https://github.com/mariolp-380

Developed with AI-assisted programming.

Copyright 2026 Mario Pontes.
