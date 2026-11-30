#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

typedef struct { int Instance; } UART_HandleTypeDef;
typedef int HAL_StatusTypeDef;
#define USART2 2
#define HAL_OK 0
static UART_HandleTypeDef huart2 = {USART2};
static char submitted[32];
static unsigned submissions;
static unsigned errors;
static HAL_StatusTypeDef HAL_UART_Transmit(UART_HandleTypeDef *u,
    const uint8_t *p, uint16_t n, uint32_t timeout) {
    (void)u; (void)p; (void)n; (void)timeout; return HAL_OK;
}
static HAL_StatusTypeDef HAL_UART_Receive_IT(UART_HandleTypeDef *u,
    uint8_t *p, uint16_t n) { (void)u; (void)p; (void)n; return HAL_OK; }
static void HAL_UART_AbortReceive(UART_HandleTypeDef *u) { (void)u; }
static uint32_t __get_PRIMASK(void) { return 0; }
static void __disable_irq(void) {}
static void __set_PRIMASK(uint32_t mask) { (void)mask; }
static void __DMB(void) {}
static void Error_Handler(void) { ++errors; }
static void Kochi_Command(const char *s) {
    assert(strlen(s) < sizeof(submitted)); strcpy(submitted,s); ++submissions;
}
#include "../uart_game.inc"
static void feed(const char *s) {
    while (*s) { rx_byte = (uint8_t)*s++; HAL_UART_RxCpltCallback(&huart2); }
    Terminal_Poll();
}
int main(void) {
    feed("153\r\n"); assert(submissions == 1 && !strcmp(submitted,"153"));
    feed("12\b53\n"); assert(submissions == 2 && !strcmp(submitted,"153"));
    feed("12\17753\r"); assert(submissions == 3 && !strcmp(submitted,"153"));
    feed("\n"); assert(submissions == 3); /* CRLF split across polls. */
    feed("abcdefghijklmnopqrstuvwxyz0123456789\n"); assert(submissions == 3);
    feed("i\n"); assert(submissions == 4 && !strcmp(submitted,"i"));
    for (unsigned i=0; i<600; ++i) feed("look\n"); /* Ring wrap. */
    assert(submissions == 604);
    for (unsigned i=0; i<300; ++i) {
        rx_byte='x'; HAL_UART_RxCpltCallback(&huart2);
    }
    assert(rx_fault); Terminal_Poll(); assert(!rx_fault && rx_tail==rx_head);
    feed("153\n"); assert(submissions == 605 && !strcmp(submitted,"153"));
    feed("par"); HAL_UART_ErrorCallback(&huart2); Terminal_Poll();
    feed("b\n"); assert(submissions == 606 && !strcmp(submitted,"b"));
    assert(!errors);
    puts("PASS: CR/LF/CRLF, backspace/delete, long lines, ring wrap/overflow and UART error recovery");
}
