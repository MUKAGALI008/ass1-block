# Blockchain Technologies 1 - Assignment 1

Student: Mukagali Amankedli

## Contribution statement

Tashkarayev Yelsultan supplied the assignment and student name. An AI assistant was
used to write the implementation, tests, README and report, and to run
the demonstration. Independent student implementation or review has not
yet been recorded.

## Task 1

The input is UTF-8 text or bytes. The message is padded and divided into
64-byte chunks. Each chunk creates 64 words, then updates the eight
32-bit working values in 64 rounds. The values are added to the running
state to form the digest. For abc and abd the two outputs differ by 122
bits. 

## Task 2

The leaves are hashes of the records in one block. Each pair of
hexadecimal hashes is concatenated and hashed again. If the last hash
does not have a partner, it is repeated. A proof records the neighbour
and whether it is on the left or right. The verifier needs the record,
these neighbours and the known root. 

## Task 3

The JSON file holds blocks and waiting records. A new file starts with a
genesis block with one message and an empty previous hash. A block has
a header plus records and the saved header hash. All clients reload the
file, and changes are saved in one replacement.

## Task 4

Mining starts from the reward record and the waiting records. The header
contains their Merkle root and the previous block hash. The nonce starts
at zero and is increased until the hexadecimal hash starts with 00. The
winning block is added to the saved chain along with an empty waiting
list. 

## Task 5

Verification starts at genesis and goes through each block in order.
It checks links, recalculates roots and header hashes, and checks the two
leading zeros for mined blocks. The first broken check gives the block
number and reason. Edited old records fail the Merkle root check. 

## Task 6

A miner chooses a command from the menu. Every command that reads or
changes the chain reloads the shared file. The menu shows the miner and
file, and can add or list records, mine, verify, display block details,
and verify a proof.

## Contribution statement

Amankeldi Mukagali supplied the assignment and student name. An AI assistant was
used to write the implementation, tests, README and report, and to run
the demonstration. Independent student implementation or review has not
yet been recorded.
