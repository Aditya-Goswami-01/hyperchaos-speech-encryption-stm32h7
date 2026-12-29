# Limitations and future work

## Security

- There is no user-supplied secret key. The initial state and parameters are constants in the source, so anyone with this code can reproduce the PRNG stream.
- The frame seed comes from the plaintext and is not sent to a receiver. Encryption and decryption are demonstrated on the same board only.
- The S-box is sent over UART in clear, and the reply includes the decrypted frame. Both are for verification.
- The final chaining pass uses no key, so it can be reversed by anyone.
- The key-sensitivity figure in the analysis script compares the ciphertext with added random noise. It does not test a change of key, so it is not reported here.
- NIST tests show statistical quality of the raw PRNG. They do not prove cryptographic security.
- No formal cryptanalysis (known-plaintext, chosen-plaintext, side-channel) was done.

## Real-time operation

At 230400 baud (8N1) the link carries about 0.18 Mbps, while 32 kHz 16-bit speech needs 0.512 Mbps. One 128 ms frame takes about 0.36 s to send and the reply about 0.72 s. This version processes speech frame by frame, not live.

## Code notes

- Frame energy and mean are computed but not used in the cipher.
- `DEBUG_MODE 1` does not compile as committed: `generate_sbox` is called without the seed argument.

## Future work

- Add a real secret key and a per-session nonce, with a defined way to share the seed.
- Use an authenticated, standard cipher as a benchmark.
- Use DMA with USB or a faster UART for live streaming.
- Test key sensitivity and differential behaviour with changed keys and inputs.
- Explore FPGA or ASIC implementation and RTP/VoIP integration.
