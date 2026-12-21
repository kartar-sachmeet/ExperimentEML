# Runner input format (`run.sh FILE`)

Plain text, one record per line. Tokens are separated by whitespace. `#` starts
a comment, and blank lines are ignored. Integers are decimal and may be negative.
Hex is not accepted, because a leading `0` would otherwise read as octal.

## Number encodings

- **Linear raw**: signed 64-bit Q32.32, so the value is `raw / 2^32`.
- **Log code**: three fields, `L s z`.
  - `L`: signed 32-bit log2 of the magnitude in Q18, so the magnitude is
    `2^(L / 2^18)`.
  - `s`: the sign, `0` or `1`.
  - `z`: the zero flag, `0` or `1`. If `z` is 1, the value is 0 and `L` and `s`
    are ignored.

## Dot products (the Qwen path)

```
dot F                      # start a dot product; F = accumulator fraction bits, 0..100 (101..127 set ovf)
l La sa za Lb sb zb        # term from two log codes (already encoded)
q xa xb                    # term from two linear raws; the RTL LOG op encodes each first
f xa xb                    # term from two reals; runner rounds to Q32.32, then as `q`
end [expect_raw [expect_ovf]]
```

- A dot product can mix `l`, `q` and `f` terms, and it needs at least one term.
- For each term, the RTL adds `La + Lb`, XORs the signs and ORs the zero flags.
  It converts the term to linear with `F` fraction bits and adds it to a
  signed 64-bit accumulator.
- At `end`, the accumulator is shifted back to Q32.32:
  - for `F > 32`, the magnitude is rounded half-up and the sign is restored;
  - for `F < 32`, it is shifted left, with an overflow check.
- `f` values are rounded to the nearest raw, with ties away from zero. A value
  outside the int64 range is a parse error.

## Single operations (spot checks and test vectors)

```
log raw        [expect_L expect_s expect_z]
exp L s z      [expect_raw expect_ovf]
add a b        [expect_raw expect_ovf]
shift a k      [expect_raw expect_ovf]   # k in -128..127; k>0 left, k<0 right with half-up rounding on magnitude
```

## Output

The runner normally prints one line per record. Use `-` for stdin.
`--quiet` prints only mismatches and the summary. `--stress SEED` takes an
unsigned decimal 64-bit seed and varies pipeline traffic.

```
log  <n> L=<int> s=<0|1> z=<0|1> [ok|MISMATCH ...]
exp  <n> raw=<int64> ovf=<0|1> value=<real> [ok|MISMATCH ...]
add  <n> raw=<int64> ovf=<0|1> value=<real> [ok|MISMATCH ...]
shift <n> raw=<int64> ovf=<0|1> value=<real> [ok|MISMATCH ...]
dot  <n> F=<F> terms=<t> raw=<int64> ovf=<0|1> value=<real> ref=<real> err=<real> [ok|MISMATCH ...]
```

`ref` is a long double estimate of the dot product before log approximation,
accumulator rounding and saturation. Very large exponents can exceed the
host floating-point range. The runner uses
`sum sign * 2^((La+Lb)/2^18)` for `l` terms and `xa*xb` for `q` and `f` terms after conversion to Q32.32 and scaling to real values.
`err = value - ref`. The last line is
`summary records=<N> checked=<C> mismatches=<M>`. The exit code is 1 if any
expectation mismatched, 2 on a parse or file error, and 3 on a pipeline protocol error.

## Overflow rule (all ops)

There is no wraparound. A linear result must lie in
`[-(2^63-1), 2^63-1]`. Outside that range, the op saturates to
`±(2^63-1)` and sets `ovf=1`. In a dot product, the flag is sticky across terms
and covers each term, each accumulation and the final shift. `F > 100` also
sets `ovf`. The runner rejects F outside 0..127. Saturation occurs at each
step, so a later cancellation or rescale can yield a small result with `ovf=1`.

## Example

```
# one Qwen row slice, F = 48
dot 48
f 0.125 -1.5
f 3.0 0.25
q 4294967296 -2147483648      # 1.0 * -0.5
end
```
