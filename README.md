# Git & GitHub Developer Widget - a Hyprland Developer Dashboard

<div align="center">
  <img src="devDashboardPreview.png" alt="Dashboard Preview on Desktop" width="900" height="auto">
</div>

A lightweight desktop widget developed in Python for monitoring local Git repositories and GitHub activity on Arch Linux with Hyprland.

## About

This project was created to provide a centralized overview of my development environment directly from my desktop.

This repository also serves as a backup of my personal scripts and configurations, making them publicly available to anyone interested in using, adapting, or extending them.

## Features

- Automatic discovery of local Git repositories.
- Monitoring of branches, commits and working tree status.
- Overview of remote GitHub repositories.
- GitHub contribution calendar.
- Recent GitHub activity tracking.
- Periodic data collection and local caching.

## Authentication and Data Collection

Remote data is retrieved through the GitHub CLI (`gh`), using its authentication mechanism without requiring manually configured access tokens.

The widget uses two GitHub APIs:

- **REST API:** retrieves account information, repositories and recent activity.
- **GraphQL API:** retrieves contribution calendar data and aggregated GitHub information.

Local repository information is collected independently through Git commands, scanning a predefined directory and identifying repositories and their respective states.

## Requirements

- Python 3
- Git
- GitHub CLI (`gh`)
- Kitty
- Arch Linux with Hyprland, for the provided desktop integration

To authenticate with GitHub, run:

```sh
gh auth login
```

To verify your authentication status:

```sh
gh auth status
```

## Desktop Integration

This repository includes build and startup scripts used in my personal Arch Linux environment.

These scripts are responsible for preparing and launching the widget, while Hyprland window rules handle its positioning, dimensions and desktop integration.

Some adjustments may be necessary depending on your Linux distribution, window manager, terminal emulator and directory structure. To reach your desirable styles and customization aswell.  

## License

This project is distributed under the **MIT License**. See the [LICENSE](./LICENSE) file for more information.
