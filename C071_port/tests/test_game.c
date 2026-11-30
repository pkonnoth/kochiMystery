#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "../kochi_game.c"

static char transcript[65536];
static void capture(const char *s) {
    assert(strlen(transcript) + strlen(s) < sizeof(transcript));
    strcat(transcript, s);
}
static void command(const char *s) { transcript[0] = 0; Kochi_Command(s); }
static void expect(const char *s, State next) { command(s); assert(state == next); }
static void inventory_roundtrip(State caller) {
    expect("i", INVENTORY);
    expect("b", caller);
}
int main(void) {
    Kochi_Init(capture);
    assert(state == MENU && strstr(transcript,"A WALK THROUGH KOCHI"));
    expect("invalid", MENU);
    expect(" START ", MODE);
    expect("1", VILLAGE);
    assert(!has_key && !has_clue && !has_code);
    inventory_roundtrip(VILLAGE);
    expect("1", FISHERMAN); assert(has_clue);
    inventory_roundtrip(FISHERMAN);
    expect("1", VILLAGE);
    expect("2", NETS);
    inventory_roundtrip(NETS);
    expect("2", NETS); assert(strstr(transcript,"Search beneath"));
    expect("1", CHURCH); assert(has_key);
    inventory_roundtrip(CHURCH);
    expect("2", CHURCH);
    expect("1", CHURCH); assert(has_code && strstr(transcript,"153"));
    expect("3", SHRINE);
    inventory_roundtrip(SHRINE);
    expect("000", SHRINE); assert(strstr(transcript,"Wrong code"));
    expect("153x", SHRINE);
    expect("153", GUARDIAN);
    inventory_roundtrip(GUARDIAN);
    expect("2", PROTECTOR_END);
    expect("1", GAME_OVER); assert(protector);
    expect("r", MENU); assert(!has_key && !has_clue && !has_code);
    expect("1", MODE); expect("2", SHRINE);
    assert(has_key && has_clue && has_code);
    expect("i", INVENTORY); assert(strstr(transcript,"153"));
    expect("i", INVENTORY); /* Opening twice must not overwrite caller. */
    expect("b", SHRINE);
    expect("153", GUARDIAN); expect("1", HUNTER_END);
    expect("1", GAME_OVER); assert(!protector);
    expect("r", MENU);
    expect("1", MODE); expect("1", VILLAGE);
    expect("2", NETS); expect("1", CHURCH); /* Fisherman is optional. */
    assert(!has_clue && has_key && !has_code);
    expect("3", SHRINE); expect("b", CHURCH);
    expect("b", NETS); expect("b", VILLAGE);
    expect("help", VILLAGE); expect("look", VILLAGE);
    expect("", VILLAGE); expect("   ", VILLAGE);
    expect("abcdefghijklmnopqrstuvwxyz0123456789", VILLAGE);
    assert(strstr(transcript,"too long"));
    /* Key gate still holds even if a future route reaches church without it. */
    has_key = 0; state = CHURCH;
    expect("3", CHURCH); assert(strstr(transcript,"need the old key"));
    transcript[0] = 0; Kochi_Init(capture);
    expect("q", QUIT); command("1"); assert(state == QUIT && !transcript[0]);
    transcript[0] = 0; Kochi_Init(capture);
    expect("1", MODE); expect("2", SHRINE); expect("153", GUARDIAN);
    expect("2", PROTECTOR_END); expect("1", GAME_OVER); expect("q", QUIT);
    puts("PASS: normal/demo, both endings, inventory returns, retry, restart, quit, invalid input and key gate");
}
