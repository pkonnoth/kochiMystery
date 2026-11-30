/* Included inside main.c's USER CODE 0 section by the preparation script.
 * UART ISR produces bytes; the foreground consumes them and runs the game.
 */
#define RX_CAPACITY 256U
static uint8_t rx_byte;
static uint8_t rx_queue[RX_CAPACITY];
static volatile uint32_t rx_head, rx_tail;
static volatile uint8_t rx_fault;
static char input_line[32];
static uint32_t input_length;
static uint8_t input_overlong, previous_cr;

static void Terminal_Write(const char *text)
{
    if (HAL_UART_Transmit(&huart2, (const uint8_t *)text,
                          (uint16_t)strlen(text), 2000) != HAL_OK) {
        Error_Handler();
    }
}

static void Terminal_Poll(void)
{
    if (rx_fault) {
        uint32_t mask = __get_PRIMASK();
        __disable_irq();
        HAL_UART_AbortReceive(&huart2);
        rx_head = rx_tail = 0;
        rx_fault = 0;
        input_length = input_overlong = previous_cr = 0;
        HAL_StatusTypeDef status = HAL_UART_Receive_IT(&huart2, &rx_byte, 1);
        __set_PRIMASK(mask);
        if (status != HAL_OK) Error_Handler();
        Terminal_Write("\r\nInput interrupted or buffer full. Please re-enter your command.\r\n> ");
        return;
    }
    while (rx_tail != rx_head) {
        if (rx_fault) return;
        uint8_t ch = rx_queue[rx_tail];
        rx_tail = (rx_tail + 1U) % RX_CAPACITY;
        if (ch == '\n' && previous_cr) { previous_cr = 0; continue; }
        previous_cr = (ch == '\r');
        if (ch == '\r' || ch == '\n') {
            Terminal_Write("\r\n");
            if (input_overlong) {
                Terminal_Write("Command too long (31 characters maximum). Try again.\r\n> ");
            } else {
                input_line[input_length] = '\0';
                Kochi_Command(input_line);
            }
            input_length = input_overlong = 0;
        } else if (ch == 8 || ch == 127) {
            if (input_length && !input_overlong) {
                --input_length;
                Terminal_Write("\b \b");
            }
        } else if (ch >= 32 && ch <= 126 && !input_overlong) {
            if (input_length < sizeof(input_line) - 1U) {
                char echo[2] = {(char)ch, '\0'};
                input_line[input_length++] = (char)ch;
                Terminal_Write(echo);
            } else {
                input_overlong = 1;
            }
        }
    }
}

void HAL_UART_RxCpltCallback(UART_HandleTypeDef *uart)
{
    if (uart->Instance != USART2) return;
    uint32_t next = (rx_head + 1U) % RX_CAPACITY;
    if (next == rx_tail) {
        rx_fault = 1;
    } else {
        rx_queue[rx_head] = rx_byte;
        __DMB();
        rx_head = next;
    }
    if (HAL_UART_Receive_IT(uart, &rx_byte, 1) != HAL_OK) rx_fault = 1;
}

void HAL_UART_ErrorCallback(UART_HandleTypeDef *uart)
{
    if (uart->Instance == USART2) rx_fault = 1;
}
