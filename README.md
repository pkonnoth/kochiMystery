# A Walk Through Kochi

**The Lost Treasure of Kappiri Muthappan**  
By **Pettrus Konnnoth**

A fictional, ASCII-based adventure inspired by Fort Kochi folklore. Explore the village, fishing nets, church, and hidden shrine; collect a key and clues; unlock the shrine; and choose the treasure's fate. The game is written in C and played through a serial terminal.

## Repository layout

This repository contains two distinct targets. The root project is the original **NUCLEO-L476RG USART2 example**. The Kochi adventure is in **`C071_port/`** and targets **NUCLEO-C071RB**. Building the root project does not build the C071 game.

| Path | Contents |
| --- | --- |
| `C071_port/kochi_game.c` and `.h` | Portable game engine, scenes, inventory, and state transitions |
| `C071_port/main.c` | C071 main program with UART input handling embedded in USER CODE blocks |
| `C071_port/uart_game.inc` | Terminal implementation used by host tests; already embedded in `main.c` |
| `C071_port/tests/` | Game and terminal host tests |
| `C071_port/PLAY.txt` | Detailed installation notes and walkthroughs |
| `Core/`, `Drivers/`, `startup/` | Original STM32L476 source, vendor dependencies, and startup code |
| `myUSART2app.ioc`, `.project`, `.cproject` | Original project configuration |
| `presentation/` | Milestone 4 PowerPoint, generation script, and screenshot/diagram assets |

## Run on NUCLEO-C071RB

You need a NUCLEO-C071RB, a USB connection through ST-LINK, STM32CubeIDE with the STM32C0 toolchain/support files, and a serial terminal.

The C071 folder is a source port, **not a complete standalone C071 CubeIDE project**. Use an existing working C071 project configured for USART2 on PA2/PA3 through the ST-LINK virtual COM port. Its generated startup code, HAL/BSP, headers, interrupt/MSP configuration, and linker script must match the board; the root repository's L476 dependencies are for a different MCU.

1. Stop the debugger and back up the working C071 project's `Core/Src/main.c`.
2. Copy `C071_port/main.c` and `C071_port/kochi_game.c` into that project's `Core/Src/`.
3. Copy `C071_port/kochi_game.h` into that project's `Core/Inc/`.
4. Refresh the project in STM32CubeIDE, ensure `kochi_game.c` is included in the build, then clean and build. Keep CMSIS headers out of source compilation, as in the working project.
5. Connect the serial terminal using the settings below, start debugging, and resume execution. Press RESET if you missed the title screen.

Do not copy `uart_game.inc` or the host tests into the MCU project. Keep CubeMX's **Keep User Code when re-generating** option enabled. See [PLAY.txt](C071_port/PLAY.txt) for the original machine-specific installation commands and prior firmware-build notes.

### Serial settings

| Setting | Value |
| --- | --- |
| Baud rate | 115200 |
| Data / parity / stop bits | 8 / none / 1 |
| Flow control | None |
| Local echo | Off; the firmware echoes input |
| Command submission | Enter; CR, LF, and CRLF are supported |

Commands are limited to 31 characters. Backspace/Delete edits input. Long commands, receive-buffer overflow, and UART errors are handled with recovery prompts.

## Controls

| Input | Action |
| --- | --- |
| Numbered choice + Enter | Select the action shown in the current scene |
| `i` or `inventory` | Open inventory during exploration, dialogue, or the puzzle |
| `b` | Close inventory or go back where offered |
| `look` | Repeat the current scene |
| `help` | Show controls |
| `r` | Restart from Game Over, clearing session progress |
| `q` | Quit from the main menu or Game Over |
| Board RESET | Restart the firmware, including after Quit |

**Normal** starts in the village with an empty inventory. **Demo** jumps to the shrine with the key and both clues. These are starting modes, not two difficulty levels. Inventory returns to the exact scene from which it was opened.

<details>
<summary>Demo walkthroughs (contains the puzzle solution and ending choices)</summary>

Press Enter after each choice.

Normal route:

```text
1    Start
1    Normal
1    Talk to fisherman; save clue
1    Return to village
2    Explore fishing nets
1    Find key and travel to church
1    Read inscription; save code
i    Inspect inventory
b    Return to church
3    Proceed to shrine
000  Demonstrate an incorrect code
153  Open the door
1    Treasure Hunter ending (or 2 for Guardian of Kochi)
1    Continue to Game Over
r    Return to main menu (or q to quit)
```

Fast demo route:

```text
1 -> 2 -> 153 -> 1 or 2 -> 1
```

The key is required. The fisherman and inscription are optional discoveries: a player who already knows the correct code can open the shrine without reading the inscription.

</details>

## Architecture

USART2 receive interrupts put bytes into a bounded ring buffer. The foreground loop assembles and edits command lines, then calls `Kochi_Command()` after Enter. The engine normalizes input, updates its state and inventory flags, and renders through a text-output callback supplied to `Kochi_Init()`.

The engine has explicit menu, mode, location, dialogue, inventory, ending, and quit states. `inventory_caller` preserves the return state. Game output is synchronous; the engine does not depend directly on STM32 HAL, so it can be tested on a host computer.

## Run the host tests

From the repository root, with Clang and sanitizer support installed:

```sh
clang -std=c11 -Wall -Wextra -Werror -fsanitize=address,undefined \
  C071_port/tests/test_game.c -o /tmp/kochi_test_game
/tmp/kochi_test_game

clang -std=c11 -Wall -Wextra -Werror -fsanitize=address,undefined \
  C071_port/tests/test_terminal.c -o /tmp/kochi_test_terminal
/tmp/kochi_test_terminal
```

The suites cover normal/demo routes, both endings, the key gate, wrong-code retries, inventory returns, restart/quit, invalid input, line endings, editing, overlong input, ring-buffer wrap/overflow, and UART error recovery. Host tests do not substitute for flashing the board and rehearsing with the classroom terminal/projector.

## Milestone 4 presentation

Open [the 10-slide PowerPoint](presentation/Kochi_Milestone_4_Pettrus_Konnnoth.pptx). It contains ASCII scene captures from the host-executed game, a flowchart, a state diagram, limitations, and timed speaker notes with demo commands.

The resource slide deliberately contains `https://github.com/USERNAME/REPOSITORY`. Replace both the visible placeholder and its hyperlink after creating a remote repository. The deck identifies the reviewed game source with a dated snapshot and SHA-256 prefix.

To regenerate the deck on macOS, install Python 3 and the Xcode Command Line Tools (Swift/AppKit), then run:

```sh
python3 presentation/build_deck.py
```

The generator uses the checked-in `presentation/assets/game_output.txt` capture and rebuilds images and the PowerPoint. If gameplay changes, update that capture as well. Regeneration overwrites the PowerPoint, including manual slide edits. Opening the existing deck does not require these development tools.

## Current limitations and next steps

- Session progress is stored in RAM; there is no persistent save or main-menu Continue option.
- Character creation/selection and actual Easy/Hard difficulty are not implemented.
- Distinct ASCII locations are present, but there is no map with player-position and item markers.
- The game has one code-lock puzzle, not three independent puzzles.
- The illustrated scenes do not constitute three collectible ASCII item artworks.

Future work includes completing those gameplay requirements, adding save/continue support, and testing the full demo on classroom equipment. The presentation describes the implemented build rather than claiming these missing features are complete.

## Acknowledgments and licensing

Thanks to the course instructor, STMicroelectronics (STM32CubeIDE, HAL, and ST-LINK), Arm CMSIS, Clang and its sanitizers, and OpenAI Codex for development/documentation assistance. The narrative is fictional and inspired by Fort Kochi folklore.

Vendor code retains its existing notices and licenses, including those under `Drivers/`. No additional project-wide license has been selected for the original game and presentation content.
