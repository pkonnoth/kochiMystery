#ifndef KOCHI_GAME_H
#define KOCHI_GAME_H

/* The caller supplies a synchronous text output function. */
void Kochi_Init(void (*write_text)(const char *));
void Kochi_Command(const char *command);

#endif
