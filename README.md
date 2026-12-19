# Python — Code College Repository

A collection of Python projects, coursework exercises, data science notebooks, and web applications built during my Code College studies.

---

## Featured Project: Alien Invasion (Arcade Shooter)

A neon-styled arcade space shooter built with **Python** and **Pygame**, compiled to **WebAssembly** via **Pygbag** so it runs directly in desktop and mobile browsers.

**[Play Alien Invasion Live in Your Browser](https://kabeloxabendlini.github.io/Kabelo-Xabendlini-Alien_Invasion_Web/)**

### Highlights & Features
* **Cross-Platform Gameplay:** Runs natively on desktop and in the browser with responsive on-screen touch controls (LEFT, RIGHT, FIRE) for mobile devices.
* **Dynamic Combat & Progression:** Multi-wave alien fleets that accelerate each level, enemy plasma fire, particle explosion effects, and persistent high-score tracking (highscore.json).
* **Collectible Power-Ups:** Defeated aliens can drop **Rapid Fire (R)**, **Energy Shield (S)**, and **Extra Life (+)** capsules.
* **Custom 8-Bit Audio:** Synthesized retro sound effects (sounds/) for lasers, alien plasma bolts, explosions, and power-up pickups.

### Controls
| Action | Desktop Key | Touch / Mouse |
| :--- | :--- | :--- |
| **Move Left / Right** | Left / Right Arrow | On-screen < / > buttons |
| **Fire Laser** | Spacebar | On-screen ^ (FIRE) button |
| **Pause / Resume** | P | — |
| **Toggle Fullscreen** | F11 | — |
| **Quit to Title / Exit** | Q (then Y or Esc) | — |

### Run Locally

```bash
python -m venv alien_env
alien_env\Scripts\activate
pip install pygame
cd alien_invasion
python main.py
```

---

## Repository Structure
* **`alien_invasion/`** — Full Pygame arcade shooter source code, sprites, and synthesized `.wav` sound effects.
* **`data_science/`** — Data analysis, visualization, and Python data science exercises.
* **`web_apps/`** — Django web applications (including `learning_logs`).
* **`pcc_3e-main/` & `Python_Work/`** — *Python Crash Course* exercises, syntax drills, and practice modules.
