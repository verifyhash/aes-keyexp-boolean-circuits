#!/usr/bin/env python3
"""
Standalone Zero-Dependency Verifier for AES-128, AES-192 & AES-256 KeyExpansion Boolean Circuits.
Checks:
  1. Strict {AND, XOR, XNOR} basis (0 NOT gates), single-assignment, no undefined wires, 0 dead gates.
  2. Exact G, AND, XOR, XNOR, GD, AD counts matching circuits/index.json and filename encodings.
  3. Exact functional equivalence against independent FIPS PUB 197 KeyExpansion on:
     - Official FIPS PUB 197 Appendix A.1, A.2, A.3 KATs (all expanded round words),
     - All-zero and all-one keys,
     - 256 deterministic pseudorandom keys per circuit (bitsliced 259-vector evaluation).
  4. Last-gate mutation control: flipping the final gate's op (XOR<->XNOR or AND->XOR) MUST fail verification.
"""
import os, sys, json, re, random, hashlib

FIPS_SBOX = [
0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16,
]
RCON = [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1b, 0x36]

FIPS_KATS = {
    128: (
        bytes.fromhex("2b7e151628aed2a6abf7158809cf4f3c"),
        bytes.fromhex(
            "a0fafe1788542cb123a339392a6c7605"
            "f2c295f27a96b9435935807a7359f67f"
            "3d80477d4716fe3e1e237e446d7a883b"
            "ef44a541a8525b7fb671253bdb0bad00"
            "d4d1c6f87c839d87caf2b8bc11f915bc"
            "6d88a37a110b3efddbf98641ca0093fd"
            "4e54f70e5f5fc9f384a64fb24ea6dc4f"
            "ead27321b58dbad2312bf5607f8d292f"
            "ac7766f319fadc2128d12941575c006e"
            "d014f9a8c9ee2589e13f0cc8b6630ca6"
        ),
    ),
    192: (
        bytes.fromhex("8e73b0f7da0e6452c810f32b809079e562f8ead2522c6b7b"),
        bytes.fromhex(
            "fe0c91f72402f5a5"
            "ec12068e6c827f6b0e7a95b95c56fec2"
            "4db7b4bd69b5411885a74796e92538fd"
            "e75fad44bb095386485af05721efb14f"
            "a448f6d94d6dce24aa326360113b30e6"
            "a25e7ed583b1cf9a27f939436a94f767"
            "c0a69407d19da4e1ec1786eb6fa64971"
            "485f703222cb8755e26d135233f0b7b3"
            "40beeb282f18a2596747d26b458c553e"
            "a7e1466c9411f1df821f750aad07d753"
            "ca4005388fcc5006282d166abc3ce7b5"
            "e98ba06f448c773c8ecc720401002202"
        ),
    ),
    256: (
        bytes.fromhex("603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4"),
        bytes.fromhex(
            "9ba354118e6925afa51a8b5f2067fcde"
            "a8b09c1a93d194cdbe49846eb75d5b9a"
            "d59aecb85bf3c917fee94248de8ebe96"
            "b5a9328a2678a647983122292f6c79b3"
            "812c81addadf48ba24360af2fab8b464"
            "98c5bfc9bebd198e268c3ba709e04214"
            "68007bacb2df331696e939e46c518d80"
            "c814e20476a9fb8a5025c02d59c58239"
            "de1369676ccc5a71fa2563959674ee15"
            "5886ca5d2e2f31d77e0af1fa27cf73c3"
            "749c47ab18501ddae2757e4f7401905a"
            "cafaaae3e4d59b349adf6acebd10190d"
            "fe4890d1e6188d0b046df344706c631e"
        ),
    ),
}

def ref_keyexp(key_bytes: bytes) -> bytes:
    Nk = len(key_bytes) // 4
    Nr = {4: 10, 6: 12, 8: 14}[Nk]
    Ntot = 4 * (Nr + 1)
    W = [list(key_bytes[4*i:4*i+4]) for i in range(Nk)]
    for i in range(Nk, Ntot):
        tmp = W[i - 1][:]
        if i % Nk == 0:
            tmp = [FIPS_SBOX[tmp[(b + 1) % 4]] for b in range(4)]
            tmp[0] ^= RCON[i // Nk - 1]
        elif Nk == 8 and i % 4 == 0:
            tmp = [FIPS_SBOX[tmp[b]] for b in range(4)]
        W.append([W[i - Nk][b] ^ tmp[b] for b in range(4)])
    return b"".join(bytes(w) for w in W[Nk:])

def parse_and_audit_slp(path: str, n_in: int, n_out: int):
    gates = []
    in_slp = False
    for line in open(path):
        s = line.strip()
        if s == "begin SLP": in_slp = True; continue
        if s == "end SLP": in_slp = False; continue
        if in_slp and s and not s.startswith("#"):
            toks = s.split()
            if len(toks) != 4:
                raise ValueError(f"Expected 4 tokens in gate line: {s}")
            op, dst, a, b = toks
            if op not in ("AND", "XOR", "XNOR"):
                raise ValueError(f"Disallowed gate op {op} (must be AND/XOR/XNOR)")
            gates.append((op, dst, a, b))

    defined = {f"k{i}" for i in range(1, n_in + 1)}
    gd = {w: 0 for w in defined}
    ad = {w: 0 for w in defined}
    counts = {"AND": 0, "XOR": 0, "XNOR": 0}
    for op, dst, a, b in gates:
        if dst in defined:
            raise ValueError(f"Duplicate assignment to wire {dst}")
        if a not in defined or b not in defined:
            raise ValueError(f"Undefined input wire in {op} {dst} {a} {b}")
        defined.add(dst)
        counts[op] += 1
        gd[dst] = max(gd[a], gd[b]) + 1
        ad[dst] = max(ad[a], ad[b]) + (1 if op == "AND" else 0)

    outs = [f"y{i}" for i in range(1, n_out + 1)]
    for o in outs:
        if o not in defined:
            raise ValueError(f"Missing output wire {o}")

    live = set(outs)
    for op, dst, a, b in reversed(gates):
        if dst in live:
            live.add(a)
            live.add(b)
    dead = sum(1 for _, dst, _, _ in gates if dst not in live)
    max_gd = max(gd[o] for o in outs)
    max_ad = max(ad[o] for o in outs)
    return gates, counts, max_gd, max_ad, dead

def eval_bitsliced(gates, n_in: int, n_out: int, keys: list) -> list:
    nt = len(keys)
    mask_all = (1 << nt) - 1
    env = {}
    for bit_idx in range(n_in):
        val = 0
        byte_i, sub = divmod(bit_idx, 8)
        shift = 7 - sub
        for t_i, kb in enumerate(keys):
            if (kb[byte_i] >> shift) & 1:
                val |= 1 << t_i
        env[f"k{bit_idx + 1}"] = val
    for op, dst, a, b in gates:
        va, vb = env[a], env[b]
        if op == "AND": env[dst] = va & vb
        elif op == "XOR": env[dst] = va ^ vb
        elif op == "XNOR": env[dst] = (va ^ vb) ^ mask_all
    return [env[f"y{i}"] for i in range(1, n_out + 1)]

def pack_expected(refs: list, n_out: int) -> list:
    res = []
    for bit_idx in range(n_out):
        val = 0
        byte_i, sub = divmod(bit_idx, 8)
        shift = 7 - sub
        for t_i, rb in enumerate(refs):
            if (rb[byte_i] >> shift) & 1:
                val |= 1 << t_i
        res.append(val)
    return res

def main():
    root = os.path.dirname(os.path.abspath(__file__))
    # First self-check FIPS 197 reference against official Appendix A KATs
    for bits, (k, expected) in FIPS_KATS.items():
        assert ref_keyexp(k) == expected, f"Reference FIPS 197 KAT mismatch for AES-{bits}!"

    index = json.load(open(os.path.join(root, "circuits", "index.json")))
    print(f"Verifying {len(index)} AES KeyExpansion circuits (FIPS 197 KAT + all-0 + all-1 + 256 random + mutation control)...")
    for entry in index:
        fpath = os.path.join(root, entry["file"])
        raw = open(fpath, "rb").read()
        sha = hashlib.sha256(raw).hexdigest()
        assert sha == entry["sha256"], f"SHA-256 mismatch for {entry['file']}"

        bits = entry["bits"]
        n_in = entry["inputs"]
        n_out = entry["outputs"]
        gates, counts, max_gd, max_ad, dead = parse_and_audit_slp(fpath, n_in, n_out)

        assert dead == 0, f"Dead gates ({dead}) in {entry['name']}"
        assert len(gates) == entry["gates"], f"Gate count mismatch in {entry['name']}"
        assert counts["AND"] == entry["and"], f"AND count mismatch in {entry['name']}"
        assert counts["XOR"] == entry["xor"], f"XOR count mismatch in {entry['name']}"
        assert counts["XNOR"] == entry["xnor"], f"XNOR count mismatch in {entry['name']}"
        assert max_gd == entry["gd"], f"GD mismatch in {entry['name']}"
        assert max_ad == entry["ad"], f"AD mismatch in {entry['name']}"

        # Verify filename encoding matches exact computed metrics
        m = re.search(r"_g(\d+)_a(\d+)_gd(\d+)_ad(\d+)\.slp$", entry["file"])
        assert m, f"Filename encoding missing in {entry['file']}"
        assert (int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))) == (len(gates), counts["AND"], max_gd, max_ad)

        rng = random.Random(19700 + bits)
        kat_key, _ = FIPS_KATS[bits]
        keys = [kat_key, bytes(bits // 8), bytes([0xFF] * (bits // 8))]
        keys += [bytes(rng.getrandbits(8) for _ in range(bits // 8)) for _ in range(256)]
        refs = [ref_keyexp(k) for k in keys]
        exp = pack_expected(refs, n_out)
        got = eval_bitsliced(gates, n_in, n_out, keys)
        assert got == exp, f"Functional mismatch in {entry['name']}"

        # Last-gate mutation control: mutating final gate MUST fail!
        mut_gates = list(gates)
        op, dst, a, b = mut_gates[-1]
        mut_op = "XNOR" if op == "XOR" else "XOR"
        mut_gates[-1] = (mut_op, dst, a, b)
        mut_got = eval_bitsliced(mut_gates, n_in, n_out, [kat_key])
        mut_exp = pack_expected([refs[0]], n_out)
        assert mut_got != mut_exp, f"Mutation control FAILED to trigger on {entry['name']}!"

        print(f"  [PASS] {entry['name']:58s} G={len(gates):5d} A={counts['AND']:4d} X={counts['XOR']:5d} XN={counts['XNOR']:4d} GD={max_gd:3d} AD={max_ad:2d} NOT=0 dead=0 mut=FAIL")

    print(f"\nALL {len(index)} CIRCUITS PASSED 100% (exact counts, FIPS 197 Appendix A KATs, 259 vectors/circuit, 0 NOT, 0 dead, mutation control PASS).")

if __name__ == "__main__":
    main()
