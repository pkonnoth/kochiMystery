#include "kochi_game.h"
#include <string.h>

typedef enum {
    MENU, MODE, VILLAGE, FISHERMAN, NETS, CHURCH, SHRINE,
    GUARDIAN, HUNTER_END, PROTECTOR_END, GAME_OVER, INVENTORY, QUIT
} State;

static State state, inventory_caller;
static unsigned char has_key, has_clue, has_code, protector;
static void (*out)(const char *);

static void show(void);
static void go(State next) { state = next; show(); }
static void reset_session(void) {
    has_key = has_clue = has_code = protector = 0;
    inventory_caller = VILLAGE;
}

static void show(void) {
    out("\r\n------------------------------------------------------------\r\n");
    switch (state) {
    case MENU:
        out("       |\\                 |\\\r\n"
            "   ____|_\\____        ____|_\\____\r\n"
            "   \\_________/        \\_________/\r\n"
            " ~~~~~~~  ~~~~~~~  ~~~~~~~  ~~~~~~~\r\n\r\n"
            "             A WALK THROUGH KOCHI\r\n"
            "      The Lost Treasure of Kappiri Muthappan\r\n\r\n"
            "A fictional adventure inspired by Fort Kochi folklore.\r\n"
            "Find a forgotten Portuguese treasure and choose its fate.\r\n\r\n"
            "[1] Start   [q] Quit\r\n"
            "Type a choice, then press Enter. Type help for controls.\r\n");
        break;
    case MODE:
        out("CHOOSE YOUR JOURNEY\r\n"
            "[1] Normal - explore Fort Kochi with an empty inventory\r\n"
            "[2] Demo   - begin at the shrine with key and clues\r\n"
            "[b] Back\r\n");
        break;
    case VILLAGE:
        out("FORT KOCHI VILLAGE\r\n"
            "   /\\       /\\        /\\\r\n"
            "  /__\\     /__\\      /__\\\r\n"
            "  |[]|_____|  |_______|[]|\r\n\r\n"
            "Salt air drifts through narrow streets. Beyond the roofs,\r\n"
            "the fishing nets rise against the evening sky. An old\r\n"
            "fisherman watches you from a weathered wooden bench.\r\n"
            "[1] Talk to fisherman   [2] Explore the fishing nets\r\n"
            "[i] Inventory\r\n");
        break;
    case FISHERMAN:
        out("THE OLD FISHERMAN\r\n"
            "\"They left more than stone walls behind, traveler. Look\r\n"
            "beneath the nets for an old key. At St. Francis Church,\r\n"
            "an inscription will guide you to a hidden shrine.\r\n"
            "Kappiri Muthappan guards what waits beyond its door.\r\n"
            "Think carefully about what you will ask of him.\"\r\n\r\n"
            "Treasure clue saved in your inventory.\r\n"
            "[1] Return to village   [i] Inventory\r\n");
        break;
    case NETS:
        out("THE CHINESE FISHING NETS\r\n"
            "              /|\r\n"
            "       ______/ |\\\r\n"
            "      / / / /  | \\\r\n"
            "     /_/_/_/___|__\\\r\n"
            " ~~~~~~~~~~~~~~|~~~~~~~~~~~~\r\n\r\n"
            "Ropes creak above the water. A rusted tackle box rests\r\n"
            "beneath a coil of rope near the wooden platform.\r\n"
            "[1] Search for the key and travel to the church\r\n"
            "[2] Ask the fisherman for a hint\r\n"
            "[b] Village   [i] Inventory\r\n");
        break;
    case CHURCH:
        out("ST. FRANCIS CHURCH\r\n"
            "             +\r\n"
            "            /\\\r\n"
            "       ____/  \\____\r\n"
            "      |  []    []  |\r\n"
            "      |     __     |\r\n"
            "      |____|  |____|\r\n\r\n"
            "The courtyard is quiet. In this tale, a faded inscription\r\n"
            "beside the church points toward a shrine down a shaded lane.\r\n"
            "[1] Read inscription   [2] Explore the courtyard\r\n"
            "[3] Proceed to shrine  [b] Fishing nets   [i] Inventory\r\n");
        break;
    case SHRINE:
        out("THE HIDDEN TREASURE SHRINE\r\n"
            "        _____________\r\n"
            "       /_____________\\\r\n"
            "       |   _______   |\r\n"
            "       |  | ? ? ? |  |\r\n"
            "       |__|___o___|__|\r\n\r\n"
            "Your old key turns, but a second lock holds the door.\r\n"
            "Three numbered wheels wait beneath a carved lamp.\r\n"
            "Enter the three-digit code.\r\n"
            "[b] Return to church   [i] Inventory\r\n");
        break;
    case GUARDIAN:
        out("KAPPIRI MUTHAPPAN\r\n"
            "           .-.-.\r\n"
            "          ( o o )\r\n"
            "           | ~ |\r\n"
            "         __|   |__\r\n"
            "        /         \\\r\n\r\n"
            "A lamp brightens. A still figure stands beside a chest.\r\n"
            "\"You have followed the clues,\" the guardian says.\r\n"
            "\"But finding a treasure does not decide what it is for.\"\r\n"
            "Inside lie coins, letters, and memories of a distant age.\r\n\r\n"
            "[1] Take the treasure   [2] Protect the treasure\r\n"
            "[i] Inventory\r\n");
        break;
    case HUNTER_END:
        out("TREASURE HUNTER\r\n"
            "        __________\r\n"
            "       /_________/|\r\n"
            "       |  * * *  ||\r\n"
            "       |____o____|/\r\n\r\n"
            "You lift the chest. The guardian steps aside in silence.\r\n"
            "At dawn you leave with a fortune, wondering which stories\r\n"
            "will disappear from Kochi along with its treasure.\r\n"
            "[1] Continue\r\n");
        break;
    case PROTECTOR_END:
        out("GUARDIAN OF KOCHI\r\n"
            "            ( )\r\n"
            "             |\r\n"
            "          ___|___\r\n"
            "          \\_____/\r\n\r\n"
            "You close the chest and promise to protect its stories.\r\n"
            "The guardian bows. As morning reaches the fishing nets,\r\n"
            "you return to the village with a new responsibility:\r\n"
            "to keep Kochi's memory alive for those yet to arrive.\r\n"
            "[1] Continue\r\n");
        break;
    case GAME_OVER:
        out("GAME OVER\r\n");
        out(protector ? "Your ending: Guardian of Kochi\r\n" :
                        "Your ending: Treasure Hunter\r\n");
        out("[r] Restart at main menu   [q] Quit\r\n");
        break;
    case INVENTORY:
        out("YOUR SATCHEL\r\n");
        out(has_key ? "[x] Old brass key\r\n" : "[ ] Old brass key\r\n");
        out(has_clue ? "[x] Treasure clue: nets -> church -> shrine\r\n" :
                       "[ ] Fisherman's treasure clue\r\n");
        out(has_code ? "[x] Inscription: the code is 153\r\n" :
                       "[ ] Church inscription\r\n");
        out("[b] Close inventory and return\r\n");
        break;
    case QUIT:
        out("Thank you for walking through Kochi.\r\n"
            "Press the board's RESET button to begin again.\r\n");
        break;
    }
    if (state != QUIT) out("> ");
}

void Kochi_Init(void (*write_text)(const char *)) {
    out = write_text;
    reset_session();
    go(MENU);
}

void Kochi_Command(const char *command) {
    char c[32];
    unsigned n = 0;
    if (state == QUIT) return;
    while (*command == ' ' || *command == '\t') ++command;
    while (*command && n < sizeof(c) - 1) {
        char ch = *command++;
        c[n++] = (ch >= 'A' && ch <= 'Z') ? (char)(ch + 'a' - 'A') : ch;
    }
    if (*command) { out("Command too long. Try a menu choice.\r\n> "); return; }
    while (n && (c[n-1] == ' ' || c[n-1] == '\t')) --n;
    c[n] = 0;
    if (!n) { out("> "); return; }
    if (!strcmp(c, "help") || !strcmp(c, "h")) {
        out("Use the numbered choices and press Enter.\r\n"
            "i = inventory during exploration; b = back where shown.\r\n"
            "look = repeat this scene; q = quit from the main/end menu.\r\n"
            "Backspace edits your input. RESET restarts the whole game.\r\n> ");
        return;
    }
    if (!strcmp(c, "look")) { show(); return; }
    if ((!strcmp(c, "i") || !strcmp(c, "inventory")) &&
        state >= VILLAGE && state <= GUARDIAN) {
        inventory_caller = state; go(INVENTORY); return;
    }
    switch (state) {
    case MENU:
        if (!strcmp(c,"1") || !strcmp(c,"start") || !strcmp(c,"p")) { go(MODE); return; }
        if (!strcmp(c,"q") || !strcmp(c,"quit")) { go(QUIT); return; }
        break;
    case MODE:
        if (!strcmp(c,"1") || !strcmp(c,"normal")) { reset_session(); go(VILLAGE); return; }
        if (!strcmp(c,"2") || !strcmp(c,"demo")) {
            reset_session(); has_key = has_clue = has_code = 1;
            out("Demo supplies the key and both clues. Code: 153.\r\n");
            go(SHRINE); return;
        }
        if (!strcmp(c,"b")) { go(MENU); return; }
        break;
    case VILLAGE:
        if (!strcmp(c,"1") || !strcmp(c,"talk")) { has_clue = 1; go(FISHERMAN); return; }
        if (!strcmp(c,"2") || !strcmp(c,"explore")) { go(NETS); return; }
        break;
    case FISHERMAN:
        if (!strcmp(c,"1") || !strcmp(c,"b")) { go(VILLAGE); return; }
        break;
    case NETS:
        if (!strcmp(c,"1") || !strcmp(c,"search")) {
            out(has_key ? "You already have the old key.\r\n" :
                          "Under the rope you find an old brass key!\r\n");
            has_key = 1; go(CHURCH); return;
        }
        if (!strcmp(c,"2") || !strcmp(c,"talk")) {
            out("\"Search beneath the rope. Then read the church inscription.\"\r\n> "); return;
        }
        if (!strcmp(c,"b")) { go(VILLAGE); return; }
        break;
    case CHURCH:
        if (!strcmp(c,"1") || !strcmp(c,"read")) {
            has_code = 1;
            out("The inscription reads: ONE voyage, FIVE lamps, THREE tides.\r\n"
                "Code 153 saved in your inventory.\r\n> "); return;
        }
        if (!strcmp(c,"2") || !strcmp(c,"explore")) {
            out("Beyond the courtyard, a shaded lane leads to the shrine.\r\n"
                "Read the inscription, then choose 3 to proceed.\r\n> "); return;
        }
        if (!strcmp(c,"3") || !strcmp(c,"proceed")) {
            if (has_key) go(SHRINE);
            else out("You need the old key. Return to the fishing nets.\r\n> ");
            return;
        }
        if (!strcmp(c,"b")) { go(NETS); return; }
        break;
    case SHRINE:
        if (!strcmp(c,"b")) { go(CHURCH); return; }
        if (!strcmp(c,"153") && has_key) {
            out("Click! The door opens. Warm lamplight spills outside.\r\n");
            go(GUARDIAN); return;
        }
        out("The lock stays shut. Wrong code; try again, or check inventory.\r\n> "); return;
    case GUARDIAN:
        if (!strcmp(c,"1") || !strcmp(c,"take")) { protector = 0; go(HUNTER_END); return; }
        if (!strcmp(c,"2") || !strcmp(c,"protect")) { protector = 1; go(PROTECTOR_END); return; }
        break;
    case HUNTER_END: case PROTECTOR_END:
        if (!strcmp(c,"1") || !strcmp(c,"continue")) { go(GAME_OVER); return; }
        break;
    case GAME_OVER:
        if (!strcmp(c,"r") || !strcmp(c,"restart")) { reset_session(); go(MENU); return; }
        if (!strcmp(c,"q") || !strcmp(c,"quit")) { go(QUIT); return; }
        break;
    case INVENTORY:
        if (!strcmp(c,"b") || !strcmp(c,"close")) { go(inventory_caller); return; }
        break;
    case QUIT: break;
    }
    out("Unknown choice. Use a choice shown above, or type help.\r\n> ");
}
