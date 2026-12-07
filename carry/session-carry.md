First check, nothing trained for it (`phase_lm_carry_memory.py`, `decay-none`, 32 chats with their own words, 218 questions, every word piece of the answer, who / where / two-step %):

| | 16,384 channels |
|---|---|
| Same chat, carrying on | 99 / 98 / 84 |
| New chat, nothing loaded | 0 / 0 / 0 |
| New chat, that chat's saved memory loaded (256 KB) | 99 / 97 / 86 |
| 4 chats' memories added into one | 63 / 76 / 14 |
| 16 added | 0 / 7 / 0 |
| 32 added | 1 / 0 / 0 |
